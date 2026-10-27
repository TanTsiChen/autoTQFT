"""Experimental matrix self-braiding search from local spectator constraints.

Complete fixed F, a single tensor generator and its summand plan are required.
Before full symbolic expansion, c_(g*g),g must act identically on the spectator
copies of each simple in g*g. Those homogeneous quadratic equations constrain
the entire matrix R(g,g); no entry is assumed nonzero. Disjoint projective
charts retain every nonzero seed direction. A finite direction is lifted with
one common nonzero scale, then exact univariate GCD intersects both hexagons.
Every resulting N/F/R is only a candidate for the full verifier.

Positive-dimensional charts, unresolved exact roots or a free scale end this
method without a coverage/nonexistence result. No family recognition, supplied
R, row-isometry assumption, acceptance shortcut or maintained route is added.
"""
from itertools import product
import time

from sympy import symbols
from sympy.polys.matrices import DomainMatrix as DM

from autotqft.backends import exact_algebraic as ALG
from autotqft.completion.hexagon import hexagon_coordinates, hexagon_terms
from method import coefficients, reconstruct_from_pairs, reverse_composites
from seed_search import finite_solutions, polynomial_expression, reverse_hexagon_blocks


def spectator_constraints(labels, fusion, F, keys, generator, unit, domain):
    """All local spectator equalities, not all generator hexagon equations.

    Each same-simple diagonal block must agree with copy one and all other
    spectator blocks must vanish. Unknown scalar/matrix outputs are eliminated
    by subtraction, not by inversion. Even when that output is a known unit or
    generator, its value is NOT imposed here; the later full equations own it.
    """
    # scientific-ref:EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
    # The braiding is natural on each summand inclusion; the spectator-copy
    # equations are a local coordinate translation, not a sufficiency theorem.
    seeds = dict(zip(keys,domain.gens,strict=True))
    value = coefficients(F,seeds,unit,domain)
    equations, count = set(), 0
    for coordinate,rows,columns,forced in reverse_composites(
            labels,fusion,value,domain,inputs=(generator,generator,generator)):
        entries = forced.to_list()
        target = coordinate[-1]
        blocks = {(f,i,j):entries[rows.index((f,1,i))][columns.index((f,1,j))]
                  for f in labels
                  for i in range(1,fusion.get((f,generator,target),0)+1)
                  for j in range(1,fusion.get((generator,f,target),0)+1)}
        for a,(f,s,i) in enumerate(rows):
            for b,(h,t,j) in enumerate(columns):
                residual = entries[a][b] - (blocks[f,i,j] if f==h and s==t else domain.zero)
                if residual:
                    assert {sum(m) for m in residual} == {2}
                    equations.add(residual.monic())
                count += 1
    return sorted(equations,key=str), count


def projective_points(equations, ring, *, observe=lambda event:None):
    """Cover every nonzero direction, including zero matrix entries.

    In chart j the first nonzero coordinate is j, earlier entries vanish and
    x_j=1. These charts are disjoint and exhaustive; no single preferred pivot
    or numerical rank choice may omit a matrix branch.
    """
    equations = tuple(equations)
    if any(len({sum(m) for m in p}) > 1 for p in equations):
        raise ValueError('projective constraints must be homogeneous')
    points, charts = [], []
    for pivot in range(ring.ngens):
        chart = [*equations,*ring.gens[:pivot],ring.gens[pivot]-1]
        solved = finite_solutions(chart,ring)
        if solved['status']=='positive_dimensional_not_solved':
            raise NotImplementedError('local projective chart is not finite')
        points.extend(solved['solutions'])
        charts.append(dict(pivot=pivot,points=len(solved['solutions'])))
        observe(dict(phase='projective_chart',completed=pivot+1,total=ring.ngens,
                     points=len(points)))
    return points, charts


def scale_constraint(labels, fusion, value, domain):
    """Intersect all scale equations, without asserting invertible braiding.

    Remove only powers of the explicitly nonzero common scale. Return its
    changed-GCD coordinates and polynomial. If no equation bounds the scale,
    this method remains unresolved. Fixed F and recovered R are still subject
    to complete independent verification, including invertibility.
    """
    common, witnesses = domain.zero, []
    counts = dict(forward=0,reverse=0)

    def include(residual,orientation,coordinate):
        nonlocal common
        counts[orientation] += 1
        if not residual:
            return
        lowest = min(m[0] for m in residual)
        equation = domain.ring.from_dict({(m[0]-lowest,):c for m,c in residual.items()}).monic()
        if common:
            a,b,following = common.gcdex(equation)
            assert a*common+b*equation == following
        else:
            following = equation
        if following != common:
            witnesses.append(dict(orientation=orientation,coordinate=[*coordinate],
                equation=str(polynomial_expression(equation)),
                gcd=str(polynomial_expression(following))))
            common = following

    for coordinate in hexagon_coordinates(labels,fusion):
        residual = domain.zero
        for sign,terms in hexagon_terms(labels,fusion,coordinate):
            term = domain.convert(sign)
            for table,key in terms:
                term *= value(table,key)
            residual += term
        include(residual,'forward',coordinate)
    for coordinate,block in reverse_hexagon_blocks(labels,fusion,value,domain):
        for i,row in enumerate(block.to_list()):
            for j,residual in enumerate(row):
                include(residual,'reverse',(*coordinate,i,j))
    if not common:
        raise NotImplementedError('no finite scale constraint was established')
    return common, witnesses, counts


def search(spec, generator, steps, *, copy=1, observe=lambda event:None):
    """N/F only -> finite matrix directions -> scale -> complete candidates."""
    if spec.get('R',{}) != {}:
        raise ValueError('projective seed search must not receive R answers')
    began = time.monotonic()
    labels,unit = tuple(spec['labels']),spec['unit']
    if generator not in labels or generator==unit:
        raise ValueError('a nonunit tensor generator is required')
    steps = tuple(tuple(row) for row in steps)
    N = {tuple(row[:3]):row[3] for row in spec['N']}
    decoder = ALG.LiteralDecoder(spec.get('coefficient_field'))
    expressions = {tuple(key.split('|')[:6])+tuple(map(int,key.split('|')[6:])):decoder(v)
                   for key,v in spec['F'].items()}
    field = ALG.Field(list(expressions.values()))
    keys = [(generator,generator,c,i,j) for c in labels
            for i,j in product(range(1,N.get((generator,generator,c),0)+1),repeat=2)]
    domain = field.K.poly_ring(*symbols('r:'+str(len(keys))))
    F = {key:domain.convert(field(value),field.K) for key,value in expressions.items()}
    equations, count = spectator_constraints(labels,N,F,keys,generator,unit,domain)
    observe(dict(phase='local_constraints',variables=len(keys),rows=count,
                 polynomials=len(equations),seconds=time.monotonic()-began))
    points,charts = projective_points(equations,domain.ring,observe=observe)
    candidates,branches = [], []
    for ordinal,point in enumerate(points):
        field = ALG.Field([*expressions.values(),*point])
        base = field.K
        seed = dict(zip(keys,map(field,point),strict=True))
        invertible = all(DM([[seed[generator,generator,c,i,j]
                            for j in range(1,n+1)] for i in range(1,n+1)],(n,n),base).det()
                         for c in labels if (n:=N.get((generator,generator,c),0)))
        if not invertible:
            branches.append(dict(direction=ordinal,singular_seed=True,candidates=0))
            continue
        domain = base.poly_ring('scale')
        scale = domain.gens[0]
        F = {key:domain.convert(field(value),base) for key,value in expressions.items()}
        R = reconstruct_from_pairs(labels,unit,N,F,{key:value*scale for key,value in seed.items()},
                                   [generator],steps,domain,copy=copy)
        constraint,witnesses,rows = scale_constraint(
            labels,N,coefficients(F,R,unit,domain),domain)
        solved = finite_solutions([constraint],domain.ring)
        if solved['status']=='positive_dimensional_not_solved':
            raise NotImplementedError('scale solving remains incomplete')
        for (root,) in solved['solutions']:
            target = ALG.Field([*expressions.values(),*point,root])
            concrete = reconstruct_from_pairs(labels,unit,N,
                {key:target(value) for key,value in expressions.items()},
                {key:target(value)*target(root) for key,value in zip(keys,point,strict=True)},
                [generator],steps,target.K,copy=copy)
            candidates.append(dict(spec,R={'|'.join(map(str,key)):ALG.serialize(value,field=target.K)
                                          for key,value in concrete.items()}))
        branches.append(dict(direction=ordinal,singular_seed=False,
            witnesses=witnesses,rows_examined=rows,
            polynomial=str(polynomial_expression(constraint)),candidates=len(solved['solutions'])))
        observe(dict(phase='scaled_candidates',completed=ordinal+1,total=len(points),
                     candidates=len(candidates),seconds=time.monotonic()-began))
    return dict(candidates=candidates,statistics=dict(seed_variables=len(keys),
        local_rows=count,local_polynomials=len(equations),projective_directions=len(points),
        projective_charts=charts,branches=branches,candidates=len(candidates),
        seconds=time.monotonic()-began))
