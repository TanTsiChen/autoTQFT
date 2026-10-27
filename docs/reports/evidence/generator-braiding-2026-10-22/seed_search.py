"""Finite experimental seed search, not a maintained solver or verifier.

Complete supplied F fixes all dependent R as polynomials in generator-side R.
Both hexagons give necessary equations without inverting unknown R matrices.
A finite solution is only a candidate: invertibility, complete coherence and
every extra physical claim still need independent checks.
Positive-dimensional/unsolved systems do not refute the input fusion category.
"""
from itertools import product
import time

from sympy import solve_poly_system, symbols
from sympy.polys.fglmtools import matrix_fglm
from sympy.polys.groebnertools import groebner
from sympy.polys.matrices import DomainMatrix as DM
from sympy.polys.orderings import lex as lex_order
from sympy.polys.rings import ring

from autotqft.backends import exact_algebraic as ALG
from autotqft.completion.hexagon import hexagon_coordinates, hexagon_terms
from method import coefficients, reconstruct, reverse_composites


def reverse_hexagon_blocks(labels, fusion, value, K):
    """All inverse-free second-hexagon residuals, including spectator copies."""
    for coordinate,rows,columns,forced in reverse_composites(labels,fusion,value,K):
        a,b,c,d = coordinate
        D = DM([[value('R',(f,c,d,i,j)) if f==g and spectator==other else K.zero
                 for g,other,j in columns] for f,spectator,i in rows],
               (len(rows),len(columns)),K)
        yield coordinate,forced-D


def polynomial_expression(polynomial):
    """Expose exact embedded coefficients, not opaque AlgebraicNumber atoms.

    SymPy's radical solver can leave re/im of an opaque coefficient in its
    roots. as_expr preserves the chosen embedding without numeric evaluation.
    Use the same conversion for equations and the original-variable lift.
    """
    return polynomial.as_expr().replace(
        lambda value:value.is_AlgebraicNumber, lambda value:value.as_expr())


def eliminate_linear(polynomials, polynomial_ring):
    """Exact affine substitution, retaining every nonlinear equation and root.

    Work sparsely: converting many-variable expressions to SymPy's dense Poly
    representation can cost more than the elimination itself. RREF divides
    only by nonzero constants in the fixed coefficient field, never by an
    unknown. Newly linear rows are eliminated in turn. The returned lift maps
    every original variable to the remaining ones; None means inconsistency.
    """
    lift = list(polynomial_ring.gens)
    rounds = 0
    while True:
        polynomials = sorted({p.monic() for p in polynomials if p}, key=str)
        if any(not any(any(m) for m in p) for p in polynomials):
            return None
        linear = [p for p in polynomials if all(sum(m) <= 1 for m in p)]
        if not linear:
            return polynomial_ring, polynomials, lift, rounds
        width, base = polynomial_ring.ngens, polynomial_ring.domain
        matrix = DM.from_dok({(i,next((j for j,e in enumerate(m) if e),width)):c
                             for i,p in enumerate(linear) for m,c in p.items()},
                            (len(linear),width+1),base)
        reduced, pivots = matrix.rref()
        if width in pivots:
            return None
        entries = reduced.to_dok()
        free = [j for j in range(width) if j not in pivots]
        replacement = {polynomial_ring.gens[pivot]:
            -sum((entries.get((i,j),base.zero)*polynomial_ring.gens[j]
                  for j in free), polynomial_ring.zero)-entries.get((i,width),base.zero)
            for i,pivot in enumerate(pivots)}
        smaller, *_ = ring(tuple(polynomial_ring.symbols[j] for j in free),base)
        polynomials = [p.compose(replacement).set_ring(smaller) for p in polynomials]
        lift = [p.compose(replacement).set_ring(smaller) for p in lift]
        polynomial_ring = smaller
        rounds += 1


def prepare(spec, generators, steps, *, copy=1, observe=lambda event: None):
    """Prepare every necessary seed equation without choosing an ideal solver.

    Return ordinary mathematical values for experimental reduction methods.
    Complete supplied F is fixed; no existing R or category verdict is used.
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
    # F is fixed. Unknown braiding coordinates need polynomial arithmetic,
    # not rational-function gcd/cancellation at every matrix operation.
    K = base.poly_ring(*variables)
    F = {key: K.convert(field(value),base) for key,value in expressions.items()}
    R = reconstruct(labels,unit,fusion,F,dict(zip(keys,K.gens)),generators,steps,K,copy=copy)
    statistics = dict(seed_variables=len(keys), complete_R_coordinates=len(R))

    def progress(phase):
        observe({**statistics,'phase':phase,'seconds':time.monotonic()-began})

    progress('symbolic_propagation')

    value = coefficients(F,R,unit,K)

    polynomials, count = set(), 0

    def include(residual):
        if residual:
            # fixed_inverse admits only coefficient-field F entries. The
            # polynomial domain cannot introduce or silently clear R poles.
            polynomials.add(residual.monic())

    for coordinate in hexagon_coordinates(labels,fusion):
        residual = K.zero
        for sign,terms in hexagon_terms(labels,fusion,coordinate):
            term = K.convert(sign)
            for table,key in terms:
                term *= value(table,key)
            residual += term
        count += 1
        include(residual)
    statistics.update(forward_rows=count, forward_polynomials=len(polynomials))
    progress('forward_equations')
    reverse_rows = 0
    for _,block in reverse_hexagon_blocks(labels,fusion,value,K):
        reverse_rows += block.shape[0]*block.shape[1]
        for residual in block.to_dok().values():
            include(residual)
    statistics.update(reverse_rows=reverse_rows, distinct_polynomials=len(polynomials))
    progress('necessary_equations')
    return dict(seed_keys=keys, coefficients=expressions, field=field,
                ring=K.ring, polynomials=sorted(polynomials,key=str), statistics=statistics)


def finite_solutions(polynomials, polynomial_ring, *, observe=lambda event: None):
    """Solve a finite polynomial system, retaining the exact original-variable lift.

    Shared by full seed equations and small projective charts. A branch not
    solved in full stays a nonresult, not an empty solution set.
    """
    began = time.monotonic()
    statistics, base = {}, polynomial_ring.domain
    def progress(phase):
        observe({**statistics,'phase':phase,'seconds':time.monotonic()-began})

    reduced = eliminate_linear(polynomials,polynomial_ring)
    if reduced is None:
        return dict(statistics,status='inconsistent_hexagon_equations',solutions=[])
    reduced_ring, polynomials, lift, rounds = reduced
    free = reduced_ring.symbols
    statistics.update(reduced_variables=len(free),reduced_polynomials=len(polynomials),
                      linear_elimination_rounds=rounds)
    progress('affine_reduction')
    if not free:
        roots, lex = [()], []
    else:
        # SymPy FGLM compares domain coefficients with Python 0, which is not
        # a valid zero test for algebraic fields. Use its existing sparse lex
        # solver directly there; keep the qualified rational FGLM path.
        ordered_ring = reduced_ring.clone(order='grevlex' if base.is_QQ else 'lex')
        basis = groebner([p.set_ring(ordered_ring) for p in polynomials],ordered_ring)
        statistics['basis_size'] = len(basis)
        progress('hexagon_ideal')
        if basis == [ordered_ring.one]:
            return dict(statistics,status='inconsistent_hexagon_equations',solutions=[])
        # The standard monomials are finite iff the leading ideal contains a
        # pure power of every variable. Use the sparse basis, not dense Poly.
        bounded = {next(i for i,e in enumerate(p.LM) if e) for p in basis
                   if sum(bool(e) for e in p.LM) == 1}
        if len(bounded) != len(free):
            return dict(statistics,status='positive_dimensional_not_solved',solutions=[])
        if base.is_QQ:
            basis = matrix_fglm(basis,ordered_ring,lex_order)
        lex = [polynomial_expression(p) for p in basis]
        progress('lexicographic_ideal')
        roots = solve_poly_system(lex,*free,strict=True)
    return dict(statistics,status='finite_hexagon_candidates',
        solutions=[[polynomial_expression(p).xreplace(dict(zip(free,root))) for p in lift]
                   for root in roots],
        reduced_variables_names=[str(v) for v in free],
        seed_lift=[str(polynomial_expression(p)) for p in lift],
        lex_basis=[str(poly) for poly in lex])


def search(spec, generators, steps, *, copy=1, observe=lambda event: None):
    """Return finite candidates from N/F only; no existing R is consulted.

    This experimental caller chooses the ordinary full ideal solve. Other
    methods may consume prepare() directly without a solver interception.
    No allocation, storage, novelty or acceptance authority is added.
    """
    began = time.monotonic()
    generators, steps = tuple(generators), tuple(tuple(step) for step in steps)
    system = prepare(spec,generators,steps,copy=copy,observe=observe)
    keys, expressions, field = system['seed_keys'], system['coefficients'], system['field']
    statistics = system['statistics']
    solved = finite_solutions(system['polynomials'],system['ring'],
        observe=lambda event:observe({**statistics,**event,'seconds':time.monotonic()-began}))
    solutions = solved.pop('solutions')
    statistics.update(solved)
    if solved['status'] != 'finite_hexagon_candidates':
        return dict(statistics,candidates=[])
    labels, unit = spec['labels'], spec['unit']
    fusion = {tuple(row[:3]):row[3] for row in spec['N']}
    candidates = []
    for solution in solutions:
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
    observe({**statistics,'phase':'finite_candidates'})
    return dict(statistics,candidates=candidates,seed_keys=[list(key) for key in keys])
