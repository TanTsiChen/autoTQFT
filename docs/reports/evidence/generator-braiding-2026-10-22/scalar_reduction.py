"""Elementary Laurent elimination on explicitly nonzero scalar channels.

For a two-term equation a*x^m+b*x^n=0 involving only nonzero variables,
x^(m-n)=-b/a. A coordinate with exponent +1 or -1 is uniquely a Laurent
monomial in the others. Substitute into EVERY equation and retain the lift.
Multiplication by nonzero monomials preserves the zero set on this domain.
No matrix entry is assumed nonzero, no higher-power root is selected, and no
general saturation, classification or category-verification claim is made.
This is experimental exact algebra, not a maintained completion route.
"""
from itertools import product
from sympy.polys.rings import ring as polynomial_ring

from autotqft.backends import exact_algebraic as ALG
from method import reconstruct
from seed_search import prepare, eliminate_linear


def substitute(terms, images, base):
    result = {}
    for powers, coefficient in terms.items():
        exponent = [0]*len(images)
        for power,(scale,image) in zip(powers,images):
            if power:
                if scale != base.one:
                    coefficient *= scale**power
                exponent = [a+power*b for a,b in zip(exponent,image)]
        key = tuple(exponent)
        result[key] = result.get(key,base.zero)+coefficient
        if not result[key]:
            del result[key]
    return result


def normalize(terms, units):
    if not terms:
        return terms
    width = len(next(iter(terms)))
    shift = tuple(min(m[i] for m in terms) if i in units else 0 for i in range(width))
    assert all(e >= 0 or i in units for m in terms for i,e in enumerate(m))
    pivot = terms[max(terms)]
    inverse = pivot**-1
    return {tuple(e-s for e,s in zip(m,shift)):c*inverse for m,c in terms.items()}


def eliminate(polynomials, ring, units, *, observe=lambda event:None):
    """Return a polynomial system, Laurent lift and reversible pivot witnesses.

    ``units`` names original variables proved nonzero by the caller. In a
    braiding these include the one-dimensional R blocks, NOT individual entries
    of larger invertible matrices. Equivalence retains the remaining nonzero
    premises; zero branches outside that domain are deliberately not described.
    Free coordinates stay in original order, including unconstrained ones.
    """
    width,base = ring.ngens,ring.domain
    unit_set = set(units)
    if any(type(i) is not int or not 0 <= i < width for i in unit_set):
        raise ValueError('nonzero variables must be original coordinate indices')
    images = [(base.one,tuple(int(i == j) for j in range(width))) for i in range(width)]
    originals = [dict(p) for p in polynomials]
    scalar_originals = [p for p in originals
                        if all(not e or i in unit_set for m in p for i,e in enumerate(m))]
    equations = scalar_originals
    certificates = []
    while True:
        selected = None
        for terms in equations:
            if len(terms) != 2 or any(e and i not in unit_set for m in terms for i,e in enumerate(m)):
                continue
            (m,a),(n,b) = sorted(terms.items())
            difference = tuple(x-y for x,y in zip(m,n))
            pivot = next((i for i,e in enumerate(difference) if abs(e) == 1),None)
            if pivot is not None:
                selected = terms,difference,pivot,-b/a
                break
        if selected is None:
            break
        original,difference,pivot,ratio = selected
        sign = difference[pivot]
        image = ratio**sign,tuple(0 if i == pivot else -sign*e for i,e in enumerate(difference))
        elementary = [(base.one,tuple(int(i == j) for j in range(width))) for i in range(width)]
        elementary[pivot] = image
        assert not substitute(original,elementary,base)
        for i,(coefficient,exponent) in enumerate(images):
            transformed = substitute({exponent:coefficient},elementary,base)
            assert len(transformed) == 1
            new_exponent,new_coefficient = next(iter(transformed.items()))
            images[i] = new_coefficient,new_exponent
        unit_set.remove(pivot)
        equations = [normalize(substitute(p,elementary,base),unit_set) for p in equations]
        equations = [dict(items) for items in {tuple(sorted(p.items())) for p in equations if p}]
        equations.sort(key=lambda p:(len(p),tuple(p)))
        certificates.append(dict(variable=pivot,sign=sign,terms=original,replacement=image))
        observe(dict(phase='scalar_elimination',eliminated=len(certificates),
                     remaining_scalar_variables=len(unit_set),scalar_equations=len(equations)))
    replay = [normalize(substitute(p,images,base),unit_set) for p in scalar_originals]
    assert {tuple(sorted(p.items())) for p in replay if p} == \
           {tuple(sorted(p.items())) for p in equations if p}
    # Compose the scalar lift first; apply it to the full mixed system ONCE.
    # Mixed equations that become scalar constraints remain in the result,
    # even though they are not used to choose additional elementary pivots.
    transformed = [normalize(substitute(p,images,base),unit_set) for p in originals]
    equations = [dict(items) for items in {tuple(sorted(p.items())) for p in transformed if p}]
    equations.sort(key=lambda p:(len(p),tuple(p)))
    free = sorted({i for p in equations for m in p for i,e in enumerate(m) if e} |
                  {i for _,m in images for i,e in enumerate(m) if e})
    assert all(i in free for i in unit_set)
    smaller = polynomial_ring(tuple(ring.symbols[i] for i in free),base,order=ring.order)[0]
    compact = [smaller.from_dict({tuple(m[i] for i in free):c for m,c in p.items()}) for p in equations]
    return smaller,compact,images,certificates,unit_set


def scalar_points(polynomials, ring, indices, order, phase):
    """Solve a checked equal-power scalar ratio case, not all scalar ideals.

    The caller selects an order and a primitive root in the coefficient field.
    Required x_i^order == x_last^order relations must occur in the actual
    equation set. All phase branches and ALL remaining scalar equations are
    retained. Each univariate GCD has checked Bezout identities; every resulting
    factor must split linearly in the field, or this method declines the case.
    """
    indices = sorted(indices)
    if not indices or type(order) is not int or order < 2:
        raise ValueError('select nonzero scalar variables and a positive root order')
    base = ring.domain
    if phase**order != base.one or len({phase**i for i in range(order)}) != order:
        raise ValueError('selected phase is not primitive of the requested order')
    pure = [p for p in polynomials if all(not e or i in indices for m in p for i,e in enumerate(m))]
    anchor = ring.gens[indices[-1]]
    for i in indices[:-1]:
        relation = ring.gens[i]**order-anchor**order
        if relation.monic() not in {p.monic() for p in pure if p}:
            raise NotImplementedError('the required scalar ratio relation is not supplied')
        product_relation = ring.one
        for k in range(order):
            product_relation *= ring.gens[i]-phase**k*anchor
        assert product_relation == relation
    line = polynomial_ring((ring.symbols[indices[-1]],),base,order=ring.order)[0]
    points = []
    for powers in product(range(order),repeat=len(indices)-1):
        phases = dict(zip(indices,[phase**p for p in powers]+[base.one]))
        projected = []
        for p in pure:
            terms = {}
            for m,c in p.items():
                for i,v in phases.items():
                    if m[i] and v != base.one:
                        c *= v**m[i]
                key = (sum(m),)
                terms[key] = terms.get(key,base.zero)+c
            q = line.from_dict({m:c for m,c in terms.items() if c})
            if q:
                lowest = min(m[0] for m in q)
                projected.append(line.from_dict({(m[0]-lowest,):c for m,c in q.items()}))
        if not projected:
            raise NotImplementedError('a positive-dimensional scalar branch remains')
        common = projected[0].monic()
        for p in projected[1:]:
            left,right,next_common = common.gcdex(p)
            assert left*common+right*p == next_common
            assert not common.rem(next_common) and not p.rem(next_common)
            common = next_common
        assert all(not p.rem(common) for p in projected)
        _,factors = common.factor_list()
        if any(p.degree() != 1 for p,_ in factors):
            raise NotImplementedError('scalar roots require an unimplemented field extension')
        rebuilt = line.one
        for p,multiplicity in factors:
            rebuilt *= p**multiplicity
        assert rebuilt.monic() == common.monic()
        for p,_ in factors:
            root = -p[(0,)]/p[(1,)]
            assert root and not common.evaluate(0,root)
            points.append({i:v*root for i,v in phases.items()})
    return points


def search(spec, generators, steps, *, order, root_of_unity, copy=1, observe=lambda event:None):
    """Finite selected-case search, declining unresolved scalar/matrix branches.

    This composes existing complete-F equation generation, nonzero scalar
    reduction, checked finite ratio branches and affine matrix elimination.
    It does not call a multivariate ideal solver or consult supplied R.
    Results remain candidates for complete independent category verification.
    """
    generators,steps = tuple(generators),tuple(tuple(step) for step in steps)
    system = prepare(spec,generators,steps,copy=copy,observe=observe)
    ring,base,keys = system['ring'],system['field'].K,system['seed_keys']
    fusion = {tuple(row[:3]):row[3] for row in spec['N']}
    units = {i for i,(a,b,c,_,_) in enumerate(keys) if fusion[a,b,c] == 1}
    smaller,equations,images,certificates,free_units = eliminate(
        system['polynomials'],ring,units,observe=observe)
    indices = {smaller.symbols.index(ring.symbols[i]) for i in free_units}
    points = (scalar_points(equations,smaller,indices,order,system['field'](root_of_unity))
              if indices else [{}])
    original_indices = [ring.symbols.index(s) for s in smaller.symbols]
    matrix_indices = [i for i in range(ring.ngens) if i not in units]
    matrix_ring = polynomial_ring(tuple(ring.symbols[i] for i in matrix_indices),base,
                                  order=ring.order)[0]
    candidates, seeds = [], []
    for ordinal,point in enumerate(points):
        point = {original_indices[i]:v for i,v in point.items()}
        unit_values = {}
        for i in units:
            coefficient,powers = images[i]
            assert all(not e or j in free_units for j,e in enumerate(powers))
            for j,e in enumerate(powers):
                if e:
                    coefficient *= point[j]**e
            assert coefficient
            unit_values[i] = coefficient
        substituted = set()
        for p in system['polynomials']:
            terms = {}
            for m,c in p.items():
                for i,v in unit_values.items():
                    if m[i] and v != base.one:
                        c *= v**m[i]
                key = tuple(m[i] for i in matrix_indices)
                terms[key] = terms.get(key,base.zero)+c
            q = matrix_ring.from_dict({m:c for m,c in terms.items() if c})
            if q:
                substituted.add(q.monic())
        reduced = eliminate_linear(substituted,matrix_ring)
        if reduced is None:
            continue
        remaining,residuals,lift,_ = reduced
        if remaining.ngens:
            raise NotImplementedError('this scalar branch still requires nonlinear matrix solving')
        assert not residuals
        values = dict(unit_values)
        values.update({i:p.get((),base.zero) for i,p in zip(matrix_indices,lift,strict=True)})
        seed = {key:values[i] for i,key in enumerate(keys)}
        full_R = reconstruct(spec['labels'],spec['unit'],fusion,
            {key:system['field'](v) for key,v in system['coefficients'].items()},
            seed,generators,steps,base,copy=copy)
        candidates.append(dict(spec,R={'|'.join(map(str,k)):ALG.serialize(v,field=base)
                                      for k,v in full_R.items()}))
        seeds.append(seed)
        observe(dict(phase='matrix_branch',completed=ordinal+1,total=len(points),
                     remaining_variables=0))
    return dict(candidates=candidates,seed_values=seeds,statistics={**system['statistics'],
        'nonzero_scalar_channels':len(units),'scalar_eliminations':len(certificates),
        'remaining_scalar_variables':len(free_units),'finite_scalar_branches':len(points),
        'matrix_seed_variables':len(matrix_indices),'candidates':len(candidates),
        'multivariate_ideal_solver_used':False})
