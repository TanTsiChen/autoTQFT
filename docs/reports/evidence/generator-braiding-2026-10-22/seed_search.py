"""Finite experimental seed search, not a maintained solver or verifier.

Complete supplied F fixes all dependent R as polynomials in generator-side R.
All forward hexagons give necessary equations in those seed variables. A finite
solution of that system is only a candidate: invertibility, the other hexagon,
full F coherence and every extra physical claim still need independent checks.
Positive-dimensional/unsolved systems do not refute the input fusion category.
"""
from itertools import product
import time

from sympy import groebner, solve_poly_system, symbols

from autotqft.backends import exact_algebraic as ALG
from autotqft.completion.hexagon import hexagon_coordinates, hexagon_terms
from method import reconstruct


def search(spec, generators, steps, *, copy=1, observe=lambda event: None):
    """Return finite candidates from N/F only; no existing R is consulted.

This deliberately simple experimental caller uses the existing reconstruction,
exact arithmetic and contraction tools. It has no allocation, storage, novelty
or acceptance authority. Its execution limit belongs to the caller.
"""
    if spec.get('R', {}) != {}:
        raise ValueError('seed search input must contain no supplied R values')
    generators, steps = tuple(generators), tuple(tuple(step) for step in steps)
    began = time.monotonic()
    labels, unit = spec['labels'], spec['unit']
    fusion = {tuple(row[:3]): row[3] for row in spec['N']}
    decode = ALG.LiteralDecoder(spec.get('coefficient_field'))
    expressions = {tuple(key.split('|')[:6])+tuple(map(int,key.split('|')[6:])):
                   decode(value) for key,value in spec['F'].items()}
    field = ALG.Field(list(expressions.values()))
    base = field.K
    keys = [(a,g,c,i,j) for a in labels if a != unit for g in generators
            for c in labels for i,j in product(
                range(1,fusion.get((a,g,c),0)+1), repeat=2)]
    variables = symbols('r:'+str(len(keys)))
    K = base.frac_field(*variables)
    F = {key: K.convert(field(value),base) for key,value in expressions.items()}
    R = reconstruct(labels,unit,fusion,F,dict(zip(keys,K.gens)),generators,steps,K,copy=copy)
    statistics = dict(seed_variables=len(keys), complete_R_coordinates=len(R))

    def progress(phase):
        observe({**statistics,'phase':phase,'seconds':time.monotonic()-began})

    progress('symbolic_propagation')

    def value(table,key):
        if table == 'R':
            return K.convert(int(key[3] == key[4])) if unit in key[:2] else R[key]
        a,b,c,d,e,f,i,j,k,l = key
        if a == unit: return K.convert(int(e == b and f == d and j == k))
        if b == unit: return K.convert(int(e == a and f == c and j == l))
        if c == unit: return K.convert(int(e == d and f == b and i == l))
        return F[key]

    polynomials, count = set(), 0
    for coordinate in hexagon_coordinates(labels,fusion):
        residual = K.zero
        for sign,terms in hexagon_terms(labels,fusion,coordinate):
            term = K.convert(sign)
            for table,key in terms:
                term *= value(table,key)
            residual += term
        count += 1
        if residual:
            # Only fixed F matrices were inverted. No seed-dependent pole may
            # be silently cleared and mistaken for an ordinary polynomial root.
            if any(any(monomial) for monomial in residual.denom):
                raise ValueError('unexpected seed-dependent denominator')
            polynomials.add(residual.numer.monic().as_expr())
    statistics.update(forward_rows=count, distinct_polynomials=len(polynomials))
    progress('necessary_equations')
    basis = groebner(sorted(polynomials,key=str),*variables,domain=base,order='grevlex')
    statistics['basis_size'] = len(basis.polys)
    progress('forward_ideal')
    if len(basis.polys) == 1 and basis.polys[0].as_expr() == 1:
        return dict(statistics,status='inconsistent_forward_equations',candidates=[])
    if not basis.is_zero_dimensional:
        return dict(statistics,status='positive_dimensional_not_solved',candidates=[])
    lex = basis.fglm('lex')
    roots = solve_poly_system([p.as_expr() for p in lex.polys],*variables,strict=True)
    candidates = []
    for solution in roots:
        # A finite root can enlarge the supplied field. Preserve exact roots
        # and embeddings rather than rounding or rejecting them as nonrational.
        result_field = ALG.Field([*expressions.values(),*solution])
        full_R = reconstruct(labels,unit,fusion,
            {key:result_field(value) for key,value in expressions.items()},
            {key:result_field(value) for key,value in zip(keys,solution)},
            generators,steps,result_field.K,copy=copy)
        candidates.append(dict(spec,R={
            '|'.join(map(str,key)):ALG.serialize(value,field=result_field.K)
            for key,value in full_R.items()}))
    statistics.update(candidate_count=len(candidates),seconds=time.monotonic()-began)
    progress('finite_candidates')
    return dict(statistics,status='finite_forward_candidates',candidates=candidates,
                seed_keys=[list(key) for key in keys],
                lex_basis=[str(poly.as_expr()) for poly in lex.polys])
