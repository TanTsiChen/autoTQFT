"""Exact arithmetic checks for A619'. Run only in instrMCPdev with python.

The infinite-family arguments are in A619P_DECISION.tex. Bounded checks here
are not classifications. Formal support systems are explicitly not categories.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import math
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'


def primes(n):
    return frozenset(int(p) for p in sp.factorint(int(n)))


def stats(degrees):
    supports = [primes(d) for d in degrees]
    rho = set().union(*supports)
    sigma = max(map(len, supports), default=0)
    return {'rho': sorted(rho), 'rho_size': len(rho), 'sigma': sigma,
            'literal_bound_holds': len(rho) <= 3*sigma-1,
            'repaired_bound_holds': len(rho) <= max(0, 3*sigma-1)}


def record(name, multiplicities, dimension):
    mult = Counter()
    for d, n in multiplicities:
        if n:
            mult[int(d)] += int(n)
    total = sum(d*d*n for d, n in mult.items())
    assert total == dimension, (name, total, dimension)
    return {'name': name, 'multiplicities': dict(sorted(mult.items())),
            'rank': sum(mult.values()), 'global_dimension': total, **stats(mult)}


def pointed_control():
    labels = list(product(range(2), repeat=2))
    S = sp.Matrix([[sp.Rational((-1)**(a*d+b*c), 2)
                    for c, d in labels] for a, b in labels])
    T = sp.diag(*[(-1)**(a*b) for a, b in labels])
    assert S*S == sp.eye(4)
    assert (S*T)**3 == S*S
    out = record('D(C2)', [(1, 4)], 4)
    out['normalized_S'] = [[str(x) for x in S.row(i)] for i in range(4)]
    out['T'] = list(map(int, T.diagonal()))
    assert not out['literal_bound_holds'] and out['repaired_bound_holds']
    return out


def ty_checks():
    zty, equiv = [], []
    for m in range(2, 65):
        n = m*m
        row = record(f'Z(TY), |A|={n}',
                     [(1, 2*n), (2, n*(n-1)//2), (m, 2*n)], 4*n*n)
        assert row['repaired_bound_holds']
        assert row['sigma'] == max(1, len(primes(m)))
        zty.append(row)
        if m % 2:
            row = record(f'E(q,+/-), |A|={n}',
                         [(1, 2), (2, (n-1)//2), (m, 2)], 4*n)
            assert row['repaired_bound_holds']
            equiv.append(row)
    return {'ZTY': zty, 'standard_modular_Z2_equivariantizations': equiv}


def type_a_checks():
    q = sp.Symbol('q')
    rational_fundamentals = []
    checked = 0
    # q is primitive of order 2(N+k); reduce the defining quantum dimension.
    for N in range(2, 17):
        for k in range(2, 17):
            order = 2*(N+k)
            f = sum(q**((N-1-2*j) % order) for j in range(N))
            rem = sp.rem(f, sp.cyclotomic_poly(order, q), q)
            checked += 1
            if not rem.has(q):
                rational_fundamentals.append([N, k, int(rem)])
    assert rational_fundamentals == [[3, 3, 2]]
    dims = Counter()
    weights = []
    for a in range(4):
        for b in range(4-a):
            bracket = lambda j: 2*sp.sin(j*sp.pi/6)
            d = sp.simplify(bracket(a+1)*bracket(b+1)*bracket(a+b+2)/bracket(2))
            assert d.is_Integer
            weights.append({'weight': [a,b], 'dimension': int(d)})
            dims[int(d)] += 1
            for t in (1,5,7,11):
                bracket_t = lambda j: sp.sin(t*j*sp.pi/6)/sp.sin(t*sp.pi/6)
                conjugate = sp.simplify(bracket_t(a+1)*bracket_t(b+1)*
                                       bracket_t(a+b+2)/bracket_t(2))
                assert conjugate == d
    assert dims == Counter({1:3, 2:6, 3:1})
    return {'exact_fundamental_scan': {'N_range': [2,16], 'k_range': [2,16],
            'pairs_checked': checked, 'rational_values': rational_fundamentals,
            'scope': 'bounded exact check; universal exclusion is proved in the report'},
            'SU3_level3': record('SU(3)_3', dims.items(), 36),
            'weights': weights, 'Galois_exponents_checked': [1,5,7,11]}


def binary_twists():
    """All 128 standard cocycles on (C2)^3, using 7 explicit exponent forms.

    The three type-I, three type-II, and one type-III cochains are verified
    individually to be normalized 3-cocycles. Every binary linear combination
    is therefore a cocycle. We do not rely on an uncomputed cohomology quotient.
    """
    V = list(product(range(2), repeat=3))
    add = lambda a,b: tuple(x^y for x,y in zip(a,b))
    def basis(a,b,c):
        return [a[i]*b[i]*c[i] for i in range(3)] + [
            a[i]*b[j]*c[j] for i,j in combinations(range(3),2)] + [a[0]*b[1]*c[2]]
    W = {(a,b,c): basis(a,b,c) for a,b,c in product(V, repeat=3)}
    zero = (0,0,0)
    for a,b in product(V, repeat=2):
        assert W[zero,a,b] == W[a,zero,b] == W[a,b,zero] == [0]*7
    for a,b,c,d in product(V, repeat=4):
        terms = [W[b,c,d], W[a,add(b,c),d], W[a,b,c],
                 W[add(a,b),c,d], W[a,b,add(c,d)]]
        assert all(sum(term[i] for term in terms) % 2 == 0 for i in range(7))
    rows = []
    for coeff in product(range(2), repeat=7):
        def w(a,b,c):
            return sum(t*u for t,u in zip(coeff,W[a,b,c])) % 2
        def alpha(g,x,y):
            return (w(g,x,y)+w(x,y,g)-w(x,g,y)) % 2
        mult = Counter()
        radicals = []
        for g in V:
            radical = [x for x in V if all(alpha(g,x,y) == alpha(g,y,x) for y in V)]
            r = len(radical)
            d = math.isqrt(8//r)
            assert d*d*r == 8
            mult[d] += r
            radicals.append(r)
        row = record('D^omega((C2)^3)', mult.items(), 64)
        row.update(coefficients=list(coeff), radical_sizes=radicals)
        assert row['repaired_bound_holds']
        rows.append(row)
    pointed = sum(r['sigma'] == 0 for r in rows)
    assert pointed == 64
    assert all(r['multiplicities'] == {1:8,2:14} for r in rows if r['sigma'])
    return {'group': '(C2)^3', 'cocycle_basis': '3 type I, 3 type II, 1 type III',
            'basis_cocycle_equations_checked': 7*8**4,
            'cocycles_checked': len(rows), 'pointed': pointed, 'nonpointed': 64,
            'projective_degree_method': 'radical of the slant cocycle commutator',
            'rows': rows}


def products():
    def spectrum_product(families):
        return {math.prod(v) for v in product(*families)}
    examples = []
    for ms in [(3,5,7,11),(15,21,35),(6,15,35,77)]:
        families = [{1,2,m} for m in ms]
        row = {'m_values': ms, **stats(spectrum_product(families))}
        assert row['rho_size'] <= 2*row['sigma']
        examples.append(row)
    common = {2,3,5,7}
    ra = common | {11,13,17,19,23,29,31}
    rb = common | {37,41,43,47,53,59,61}
    def artificial(r):
        return {1,math.prod(common)} | {p*q for p,q in combinations(r,2)}
    A,B = artificial(ra),artificial(rb)
    out = {'real_family_products': examples,
           'formal_support_obstruction': {'warning': 'NOT asserted to be fusion categories',
              'A': stats(A), 'B': stats(B), 'product': stats(spectrum_product([A,B])),
              'A_dimensions': sorted(A), 'B_dimensions': sorted(B),
              'both_prime_graphs': 'complete on 11 vertices'}}
    assert out['formal_support_obstruction']['A']['literal_bound_holds']
    assert out['formal_support_obstruction']['B']['literal_bound_holds']
    assert out['formal_support_obstruction']['product']['rho_size'] == 18
    assert out['formal_support_obstruction']['product']['sigma'] == 6
    return out


def main():
    OUT.mkdir(exist_ok=True)
    checks = {'pointed_counterexample': pointed_control(),
              'S3_all_twists': record('D^omega(S3)', [(1,2),(2,4),(3,2)],36),
              'Rep_A5_control': record('Rep(A5), symmetric',[(1,1),(3,2),(4,1),(5,1)],60),
              'TY':ty_checks(), 'type_A':type_a_checks(),
              'binary_abelian_twists':binary_twists(), 'Deligne_products':products(),
              'Nikshych_center_prime_bound': {
                  'status':'proved from global dimension; no full center spectrum computed',
                  'global_dimension':'16*p^4, p odd prime',
                  'rho_subset':[2,'p'], 'rho_size_at_most':2},
              'nonpointed_counterexample_dimension_lower_bound': 900}
    (OUT/'family_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(json.dumps({'passed':True, 'literal_counterexample':'D(C2)',
                      'TY_m_values':63, 'type_A_pairs':225,
                      'explicit_binary_cocycles':128,
                      'nonpointed_counterexamples_found':0},indent=2))


if __name__ == '__main__':
    main()
