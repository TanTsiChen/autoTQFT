"""Exact, reproducible round-4 arithmetic and finite-group gauntlet.

No assertion below upgrades a based ring to a category. Existence of the
standard group/WZW/near-group fixtures is a separately cited input.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb, factorial, gcd, isqrt, prod
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import sympy as sp
from exact_groups import (abelian, cyclic, dihedral, dicyclic, symmetric,
                          sl2, agl_prime, agl_binary)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def power_covers(base, exponent, target):
    """Compare base**exponent >= target without constructing a huge power."""
    value, needed = 1, 0
    while value < target:
        value *= base
        needed += 1
    return exponent >= needed


@lru_cache(None)
def partitions(n, largest=None):
    if n == 0:
        return ((),)
    largest = n if largest is None else min(n, largest)
    return tuple((a,) + tail for a in range(largest, 0, -1)
                 for tail in partitions(n-a, a))


def partition_counts(limit):
    p = [1] + [0] * limit
    sigma = [0] * (limit+1)
    for j in range(1, limit+1):
        for k in range(j, limit+1):
            p[k] += p[k-j]
        for k in range(j, limit+1, j):
            sigma[k] += j
    b = [0] * (limit+1)
    for j in range(1, limit+1):
        for k in range(j, limit+1, j):
            b[k] += j * sigma[j]
    rank = [1] + [0] * limit
    for k in range(1, limit+1):
        numerator = sum(b[j] * rank[k-j] for j in range(1, k+1))
        assert numerator % k == 0
        rank[k] = numerator // k
    return p, rank


def hook_degree(lam):
    hooks = prod(lam[i]-j + sum(lam[k] > j for k in range(i+1, len(lam)))
                 for i in range(len(lam)) for j in range(lam[i]))
    return factorial(sum(lam)) // hooks


@lru_cache(None)
def wreath_degrees(m, colors):
    if colors == 0:
        return (1,) if m == 0 else ()
    answer = []
    for size in range(m+1):
        for lam in partitions(size):
            a = comb(m, size) * hook_degree(lam)
            answer.extend(a*b for b in wreath_degrees(m-size, colors-1))
    assert sum(a*a for a in answer) == colors**m * factorial(m)
    return tuple(answer)


def symmetric_double_spectrum(n):
    dims = []
    for lam in partitions(n):
        counts = Counter(lam)
        cent_order = prod(l**m * factorial(m) for l, m in counts.items())
        degs = [1]
        for l, m in counts.items():
            degs = [a*b for a in degs for b in wreath_degrees(m, l)]
        dims.extend((factorial(n) // cent_order) * a for a in degs)
    assert sum(d*d for d in dims) == factorial(n)**2
    assert all(factorial(n)**2 % (d*d) == 0 for d in dims)
    return dict(sorted(Counter(dims).items()))


@lru_cache(None)
def class_lower(order):
    """Necessary class-equation bound, requiring no small-group classification.

    Every nonidentity conjugacy class has size a proper divisor of |G|.
    Minimize the number of such divisor summands totaling |G|-1.
    """
    if order == 1:
        return 1
    divisors=[d for d in range(1,order) if order % d == 0]
    coins=[0]+[order]*order
    for total in range(1,order):
        coins[total]=1+min(coins[total-d] for d in divisors if d<=total)
    return 1+coins[order-1]


def fibonacci_power_covers(exponent, target):
    if power_covers(3,exponent,target):
        return True
    # ((5+sqrt(5))/2)^e=(a+b sqrt(5))/den; b>=0.
    a,b,den=1,0,1
    for _ in range(exponent):
        a,b,den=5*a+5*b,a+5*b,2*den
    x=target*den-a
    return x<=0 or x*x<=5*b*b


def all_small_order_bounds():
    rows = []
    for n in range(1, 61):
        for h in range(1, n+1):
            if n % h:
                continue
            # In (Vec_G^omega)^H the identity orbit contributes k(H),
            # every other orbit at least one (possibly projective) irrep.
            r = class_lower(h) + max(class_lower(n)-1, (n-1+h-1)//h)
            ok = fibonacci_power_covers(r-1,n*h)
            assert ok, (n, h, r)
            rows.append(dict(order=n, subgroup_order=h, wall_rank_lower=r,
                             dimension=n*h, candidate_pass=ok, base3_pass=n*h<=3**(r-1)))
    magnetic = []
    for n in range(1, 61):
        for q in range(1, n+1):
            if n % q:
                continue
            r = class_lower(n) + class_lower(q)-1
            assert fibonacci_power_covers(r-1,n*q), (n, q, r)
            magnetic.append(dict(order=n, quotient_order=q, rank_lower=r,
                                 dimension=n*q, candidate_pass=True,base3_pass=n*q<=3**(r-1)))
    save('all_orders_through_60_bounds.json', {
        'grade': 'EXACT_CLASS_EQUATION_CERTIFICATE_NOT_GROUP_ENUMERATION',
        'theorem_input': 'Class sizes are proper divisors of the group order',
        'class_number_lower_bounds': {n:class_lower(n) for n in range(1,61)},
        'electric_and_twisted_wall_bounds': rows,
        'untwisted_magnetic_wall_bounds': magnetic})


def group_corpus():
    constructors = [lambda n=n: cyclic(n) for n in range(1, 61)]
    constructors += [lambda n=n: dihedral(n) for n in range(2, 31)]
    constructors += [lambda n=n: dicyclic(n) for n in range(2, 16)]
    constructors += [lambda n=n: symmetric(n) for n in range(2, 7)]
    constructors += [lambda: symmetric(5, True), lambda: sl2(3),
                     lambda: sl2(7, True), lambda: agl_binary(2, 0b111),
                     lambda: agl_binary(3, 0b1011)]
    constructors += [lambda p=p: agl_prime(p) for p in [3, 5, 7, 11, 13]]
    constructors += [lambda m=m: abelian(m) for m in
                     [(2,2), (2,2,2), (2,2,2,2), (2,2,2,2,2),
                      (3,3), (3,3,3), (4,2), (4,4), (4,2,2), (5,5)]]
    rows, walls, magnetic = [], [], []
    for construct in constructors:
        g = construct()
        rank = g.double_rank()
        k = len(g.classes())
        assert g.n**2 <= 3**(rank-1)
        assert g.n <= 3**(k-1)
        rows.append(dict(name=g.name, order=g.n, classes=k, double_rank=rank,
                         dimension=g.n**2, base3_pass=True,
                         class_sizes=sorted(map(len, g.classes()))))
        # Full subgroup lattices for the small noncyclic examples, and S3,S4.
        if g.n <= 60 and not g.name.startswith('C') or g.name in ['C4', 'C6']:
            subs = g.subgroups()
        else:
            subs = [frozenset([g.e]), frozenset(range(g.n))]
        if g.name.startswith('S') and g.name[1:].isdigit() and int(g.name[1:]) >= 3:
            h = frozenset(i for i, p in enumerate(g.elements) if p[-1] == len(p)-1)
            if h not in subs:
                subs.append(h)
        if g.name.startswith('AGL'):
            h = frozenset(i for i, a in enumerate(g.elements) if a[1] == 0)
            if h not in subs:
                subs.append(h)
        for h in subs:
            r, sizes = g.wall_rank(h)
            assert g.n*len(h) <= 3**(r-1), (g.name, len(h), r)
            walls.append(dict(group=g.name, subgroup=sorted(h), subgroup_order=len(h),
                              rank=r, dimension=g.n*len(h), orbit_sizes=sizes,
                              base3_pass=True))
            if g.normal(h):
                mr = g.magnetic_wall_rank(h)
                md = g.n*g.n//len(h)
                assert md <= 3**(mr-1), (g.name, len(h), mr)
                magnetic.append(dict(group=g.name, normal=sorted(h), normal_order=len(h),
                                     quotient_order=g.n//len(h), rank=mr, dimension=md,
                                     base3_pass=True))
        print(f'{g.name}: order={g.n}, k={k}, rank D={rank}, H-tests={len(subs)}', flush=True)
    save('groups.json', rows)
    save('electric_walls.json', walls)
    save('magnetic_walls.json', magnetic)
    return rows, walls, magnetic


def double_s4_witness():
    g = symmetric(4)
    c = g.index[(1, 2, 0, 3)]
    cl = next(x for x in g.classes() if c in x)
    factors = {a for a in cl if int(g.T[g.inv[a], c]) in cl}
    central = g.centralizer(c)
    remaining, orbits = set(factors), []
    while remaining:
        a = min(remaining)
        orb = sorted(map(int, set(g.conj[list(central), a])))
        orbits.append(orb)
        remaining -= set(orb)
    assert len(orbits) == 2
    # Character rows of S4, columns 1,(12),(12)(34),(123),(1234).
    chars = [[1,1,1,1,1], [1,-1,1,1,-1], [2,0,2,-1,0],
             [3,1,-1,0,-1], [3,-1,-1,0,1]]
    weights = [1,6,3,8,6]
    fusion = [[[sum(a*b*c*w for a,b,c,w in zip(x,y,z,weights))//24
                for z in chars] for y in chars] for x in chars]
    for x,y,z in product(chars, repeat=3):
        v = sum(a*b*c*w for a,b,c,w in zip(x,y,z,weights))
        assert v >= 0 and v % 24 == 0
    assert max(v for a in fusion for b in a for v in b) == 1
    save('s4_center_multiplicity.json', dict(
        rep_S4_max_multiplicity=1, rep_S4_fusion=fusion,
        output=list(g.elements[c]), class_size=len(cl), centralizer_order=len(central),
        factorizations=[[list(g.elements[a]), list(g.elements[int(g.T[g.inv[a],c])])]
                        for a in sorted(factors)],
        centralizer_orbits=[[list(g.elements[a]) for a in orbit] for orbit in orbits],
        coefficient_trivial_flux_squared_to_itself=len(orbits)))


def symmetric_tests():
    p, r = partition_counts(200)
    n_center = next(n for n in range(1, 201) if r[n] > p[n]**2)
    n_cubic = next(n for n in range(1, 201) if factorial(n)**2 > r[n]**3)
    rows = [dict(n=n, rep_rank=p[n], double_rank=r[n],
                 order=str(factorial(n)), cubic_bound_holds=factorial(n)**2 <= r[n]**3,
                 center_square_bound_holds=r[n] <= p[n]**2,
                 proposed_rank_bound_holds=power_covers(3,r[n]-1,factorial(n)**2))
            for n in range(1, 41)]
    # Use a much smaller sufficient exponent, avoiding gigantic powers 3^r.
    assert all(power_covers(3,2*p[n]-2,factorial(n)**2) for n in range(1, 152))
    # Tail: subsets of distinct parts 2,...,m+1, padded with ones.
    assert all(2**m-2 >= 2*((m+1)*(m+4)//2-1)**2 for m in range(16, 80))
    save('symmetric_families.json', dict(rows=rows, first_center_square_failure=n_center,
         first_cubic_failure=n_cubic, exact_prefix_through=151,
         tail_proof='For n>=152, p(n)>=2^m, m(m+3)/2<=n<(m+1)(m+4)/2. '
                    '2^m-2>=2 n^2 for m>=16 (base and induction); (n!)^2<=2^(2 n^2).',
         generating_function='sum rank(D(S_n))*t^n = product_(j>=1) (1-t^j)^(-sigma_1(j))'))
    spectra = {f'D(S{n})': symmetric_double_spectrum(n) for n in range(1, 7)}
    for n in range(1, 7):
        assert sum(spectra[f'D(S{n})'].values()) == r[n]
    save('symmetric_double_dimensions.json', spectra)


def gaussian_binomial(n, k, p):
    return prod(p**(n-j)-1 for j in range(k)) // prod(p**(k-j)-1 for j in range(k))


def boundary_tests():
    rows = []
    for p in [2,3,5,7]:
        for n in range(0, 17):
            terms = [gaussian_binomial(n,k,p)*p**(k*(k-1)//2) for k in range(n+1)]
            count = sum(terms)
            assert count == prod(1+p**j for j in range(n))
            rows.append(dict(p=p,n=n,input_dimension=p**n,bulk_dimension=p**(2*n),
                             boundary_count=count,terms=terms,
                             number_subgroups=sum(gaussian_binomial(n,k,p) for k in range(n+1))))
    save('pointed_boundaries.json', rows)


def twisted_tests():
    # omega(a,b,c)=(-1)^(a0*b1*c2) on (C2)^3. All equations are mod 2.
    els = list(product(range(2), repeat=3))
    def add(a,b): return tuple(x^y for x,y in zip(a,b))
    def w(a,b,c): return a[0]*b[1]*c[2]
    for a,b,c,d in product(els, repeat=4):
        assert (w(b,c,d)-w(add(a,b),c,d)+w(a,add(b,c),d)
                -w(a,b,add(c,d))+w(a,b,c)) % 2 == 0
    spectra, radicals = Counter(), []
    for g in els:
        def alpha(x,y): return (w(g,x,y)+w(x,y,g)-w(x,g,y)) % 2
        rad = [x for x in els if all(alpha(x,y)==alpha(y,x) for y in els)]
        deg2 = len(els)//len(rad)
        deg = isqrt(deg2)
        assert deg*deg == deg2
        spectra[deg] += len(rad)
        radicals.append(dict(flux=g, radical_size=len(rad), irrep_degree=deg))
    assert spectra == {1:8, 2:14}
    assert sum(d*d*m for d,m in spectra.items()) == 64
    cyclic_twists = [dict(order=n, cocycle=t, double_rank=n*n, double_dimension=n*n,
                          base3_pass=n*n <= 3**(n*n-1))
                     for n in range(1, 21) for t in range(n)]
    save('twisted_doubles.json', dict(typeIII_C2_cubed=dict(rank=22,dimension=64,
         spectrum=dict(spectra),radicals=radicals,cocycle_equations=8**4),
         cyclic=cyclic_twists,
         scope='Cyclic all cocycle classes use cyclic H^2=0; type-III explicitly verified.'))


def fiber_tests():
    # Generic C2 fiber powers of any L of order <=60, H=ker(L->C2).
    bounds = []
    for h in range(1, 31):
        t = class_lower(h)
        if h == 1:
            bounds.append(dict(kernel_order=1, comment='Every fiber power is C2.'))
            continue
        # k(G_k)>=ceil(k(H)^k/2)+1; hence rank D>=2ceil(t^k/2)+1.
        for k in range(2, 9):
            kg = (t**k+1)//2+1
            assert power_covers(3,kg-1,2*h**k)
            assert power_covers(3,2*kg-2,4*h**(2*k))
            assert power_covers(3,t**k,2*h**(2*k))
        # Sufficient step inequalities, independent of k>=2.
        assert 3**((t-1)*t*t//2) >= h*h
        bounds.append(dict(kernel_order=h,kernel_classes_lower=t,checked_k=list(range(2,9)),
                          generic_tail='exponential class lower bound; see FLAGSHIP.tex'))
    exact = []
    for k in [1,2,3,10,25,50,100]:
        rank = (64**k+7*52**k)//2
        dim = 4*400**k
        # 3^(rank-1)>=3^(10k)>=4*400^k, k>=1.
        assert rank-1 >= 10*k
        assert 3**(10*k) >= dim
        exact.append(dict(k=k,order=str(2*20**k),rank=str(rank),dimension=str(dim),
                          sufficient_exponent=10*k,base3_pass=True))
    save('fiber_products.json', dict(generic_bounds=bounds,
         A13_family_exact_formula=exact,
         formula_source='Read-only A13 refutation; rank formula independently replayed separately.',
         asymptotic='log dimension is O(k), log rank is Omega(k); '
                    'log of the proposed RHS is exponential in k.'))


def ring_canon():
    rows = []
    for r in range(1, 8):
        payload = json.loads((ROOT/'inputs'/'rings'/f'rings_rank{r}.json').read_text())
        for z, ring in enumerate(payload['replay']['rings']):
            N = np.zeros((r,r,r),dtype=np.int64)
            for a,b,c,v in ring['N']:
                N[int(a)-1,int(b)-1,int(c)-1]=v
            assert np.array_equal(N[0],np.eye(r,dtype=np.int64))
            for a,b,c in product(range(r),repeat=3):
                assert np.array_equal(N[a,b] @ N[:,c], N[b,c] @ N[a])
            dual=[a-1 for a in ring['dual']]
            assert all(N[a,b,0] == int(dual[a]==b) for a,b in product(range(r),repeat=2))
            # Exact upper bound: d_i=rho(N_i)<=max row sum <=r,
            # so D<=r^3, enough when r>=5. Small ranks use spectral intervals.
            upper = sum(int(max(N[i].sum(axis=1)))**2 for i in range(r))
            c=(5+sp.sqrt(5))/2
            if r >= 5:
                assert bool(sp.simplify(c**(r-1)-upper)>0)
                grade='integer_row_sum_upper_bound'
            elif r <= 2:
                dims=[sp.Integer(1)] if r==1 else [sp.Integer(1),
                     (1+sp.sqrt(5))/2 if N[1,1,1] else sp.Integer(1)]
                assert all(sp.simplify(dims[a]*dims[b]-sum(int(N[a,b,j])*dims[j]
                           for j in range(r)))==0 for a,b in product(range(r),repeat=2))
                upper=sp.simplify(sum(d*d for d in dims))
                assert sp.simplify(c**(r-1)-upper).is_nonnegative
                grade='exact_algebraic_dimension_vector'
            else:
                # Collatz bounds are rational certificates, not rounded roots.
                B=sp.Matrix(N.sum(axis=0).tolist())
                v=B**20*sp.ones(r,1)
                bounds=[]
                for i in range(r):
                    w=sp.Matrix(N[i].tolist())*v
                    bounds.append(max(w[a]/v[a] for a in range(r)))
                upper=sum(x*x for x in bounds)
                assert sp.simplify(c**(r-1)-upper).is_positive
                grade='rational_Collatz_dimension_upper_bound'
            rows.append(dict(rank=r,index=z,dimension_or_upper_bound=str(upper),
                             grade=grade,category_claim=False,pass_bound=True))
    assert len(rows)==115
    save('ring_canon.json',rows)


def small_cards():
    c=(5+sp.sqrt(5))/2
    known=[('Vec',1,sp.Integer(1)),('Fibonacci',2,c),('Ising',3,sp.Integer(4)),
           ('Rep(S3)',3,sp.Integer(6)),('near-group C2+2',3,6+2*sp.sqrt(3)),
           ('near-group C3+3',4,(21+3*sp.sqrt(21))/2),
           ('near-group C3+6',4,24+12*sp.sqrt(3)),
           ('Haagerup rank 4 Morita partner',4,(39+9*sp.sqrt(13))/2),
           ('Haagerup-Izumi C3',6,(39+9*sp.sqrt(13))/2)]
    rows=[]
    for name,r,D in known:
        margin=sp.simplify(c**(r-1)-D)
        assert margin.is_nonnegative
        rows.append(dict(name=name,rank=r,dimension=str(D),margin=str(margin),
                         evidence='exact scalar; existence cited, no associator replay'))
    bad=4+2*sp.sqrt(2)
    assert sp.simplify(bad-c).is_positive
    save('small_categories.json',dict(categories=rows,rank2_ring_counterexample={
         'rule':'X^2=1+2X','dimension':str(bad),'rank':2,
         'categorification':'excluded by Ostrik rank-two classification'},
         conjugate_witness={'category':'SU(2)_8','label':4,'dimension':'1+sqrt(5)',
                            'other_conjugate':'1-sqrt(5)','comparison':'1-sqrt(5)<-1'},
         near_group_divisibility={'group_order':3,'multiplicity':6,'quotient':2,'remainder':1},
         ising={'dimension':4,'twist_order':16,'twist_exponents':['0','1/2','1/16']}))
    # Integer checks of the rank identities and of the Ising switch.
    extension=[]
    for n in range(1,31):
        for f in range(n+1):
            p=n-f
            a,b=3*n+p,3*n+f
            assert a<=4*n and 4*min(a,b)<=7*(2*n)
            extension.append(dict(centralizer_rank=2*n,fixed=f,free_odd_pairs=p,
                                  extension_rank=a,ising_switch_rank=b))
    save('minimal_extension_ranks.json',extension)


def main():
    assert Path(sys.executable).parent.parent.name == '<local-python-env>', sys.executable
    save('environment.json',dict(python=sys.executable,version=sys.version,
         sympy=sp.__version__,numpy=np.__version__,arithmetic='integers, rational, exact algebraic'))
    all_small_order_bounds()
    symmetric_tests()
    boundary_tests()
    twisted_tests()
    fiber_tests()
    double_s4_witness()
    small_cards()
    ring_canon()
    rows,walls,magnetic=group_corpus()
    save('coverage.json',dict(explicit_groups=len(rows),electric_wall_tests=len(walls),
         magnetic_wall_tests=len(magnetic),full_smallgroups_database_used=False,
         all_orders_through_60='covered by exact class-equation lower-bound certificates',
         arbitrary_omega_through_60='double/electric rank lower bound, not explicit cocycles',
         twisted_magnetic_condensations='only untwisted or compatible descent; arbitrary twists not asserted',
         warning='Passing this corpus does not establish novelty, rank finiteness, or categorification.'))
    print('Completed exact corpus.',flush=True)


if __name__=='__main__':
    main()
