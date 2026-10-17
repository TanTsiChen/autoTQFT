"""Exact, claim-scoped certificates for the round-6 symmetry cards.

Categorical existence and CFT classifications are explicit cited inputs, not
outputs of arithmetic. No floating point is used. Run in instrMCPdev.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product, combinations
from math import gcd, isqrt
import json
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'


def save(name, value):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(value, indent=2, default=str) + '\n')


@lru_cache(None)
def binary_subspaces(n):
    """Every actual subspace of F2^n, with canonical frozenset keys."""
    levels = [{frozenset([0])}]
    for d in range(n):
        next_level = set()
        for H in levels[-1]:
            for x in range(1, 1 << n):
                if x not in H:
                    next_level.add(H | frozenset(h ^ x for h in H))
        levels.append(next_level)
    result = tuple(sorted(set().union(*levels), key=lambda h: (len(h), sorted(h))))
    gaussian = sum(gaussian_binomial(n, d) for d in range(n + 1))
    assert len(result) == gaussian
    return result


def gaussian_binomial(n, d, p=2):
    ans = Q(1)
    for i in range(d):
        ans *= Q(p ** (n - i) - 1, p ** (d - i) - 1)
    assert ans.denominator == 1
    return ans.numerator


def hyperbolic_q(x, m):
    return sum(((x >> (2*i)) & 1) * ((x >> (2*i+1)) & 1)
               for i in range(m)) % 2


def type_ii_exponent(a, b, c, m):
    return sum(((a >> (2*i)) & 1) * ((b >> (2*i+1)) & 1)
               * ((c >> (2*i+1)) & 1) for i in range(m)) % 2


def pointed_phases():
    rows = []
    for m in (1, 2, 3):
        n = 2*m
        spaces = binary_subspaces(n)
        admissible = [H for H in spaces if all(hyperbolic_q(x, m) == 0 for x in H)]
        max_order = max(map(len, admissible))
        assert max_order == 2 ** m
        ranks = Counter()
        minimizers = []
        for H in admissible:
            h = len(H).bit_length() - 1
            # H^2(C2^h,U(1)) consists of alternating bicharacters.
            cocycles = 2 ** (h*(h-1)//2)
            ranks[2**n // len(H)] += cocycles
            if len(H) == max_order:
                minimizers.append(sorted(H))
        expected_max_subspaces = 2
        for i in range(1, m):
            expected_max_subspaces *= 2**i + 1
        assert len(minimizers) == expected_max_subspaces
        rows.append(dict(m=m, group_order=2**n, anomaly_order=2,
                         all_subspaces=len(spaces), admissible_subspaces=len(admissible),
                         min_vacua=2**m, phase_rank_histogram=dict(sorted(ranks.items())),
                         maximal_isotropic_subspaces=minimizers,
                         categorical_input='Pointed module classification and H^3 restriction via quadratic forms'))
    # Independently check normalized 3-cocycle equations for the two smallest cases.
    checked = 0
    for m in (1, 2):
        size = 2**(2*m)
        w = lambda a, b, c: type_ii_exponent(a, b, c, m)
        for a, b, c, d in product(range(size), repeat=4):
            assert (w(b,c,d) + w(a,b^c,d) + w(a,b,c)
                    - w(a^b,c,d) - w(a,b,c^d)) % 2 == 0
            checked += 1
        for a, b in product(range(size), repeat=2):
            assert w(0,a,b) == w(a,0,b) == w(a,b,0) == 0
    # Even though G is abelian, its normalizer action on module cochains can
    # be affine. Here the slant cocycle is a coboundary, so no H^2 labels are
    # identified. Verify using phases in Z/4, without floating roots of unity.
    slant_checks = 0
    for m in (1,2,3):
        size=2**(2*m)
        w=lambda a,b,c:type_ii_exponent(a,b,c,m)
        f=lambda g,a:sum(((g>>(2*i))&1)*((a>>(2*i+1))&1) for i in range(m)) % 4
        for g,a,b in product(range(size),repeat=3):
            slant=2*(w(g,a,b)+w(a,b,g)-w(a,g,b)) % 4
            coboundary=(f(g,a)+f(g,b)-f(g,a^b)) % 4
            assert slant==coboundary
            slant_checks+=1
    # C4 extension: q is its quotient coordinate, h its kernel coordinate.
    extension = []
    for q, h, r, k in product(range(2), repeat=4):
        v = ((q+r) % 2, (h+k+q*r) % 2)
        assert (q+2*h+r+2*k) % 4 == v[0]+2*v[1]
        extension.append(dict(left=[q,h], right=[r,k], product=v))
    save('pointed_phases.json', dict(hyperbolic=rows, cocycle_quadruples=checked,
        normalizer_slant_triples=slant_checks,
        normalizer_action='Trivial on H^2 labels: i_g omega = delta(i^(sum g_x*a_y)), checked exactly.',
        morita_C4_extension=extension,
        morita_pair=dict(pointed_C4_ranks=[1,2,4], twisted_V4_ranks=[2,2,4],
                        phase_counts=[3,3], min_vacua=[1,2],
                        construction='Dualize Vec_C4 at its subgroup C2; dual associator is (-1)^(chi*q2*q3).')))
    # Primitive and nonprimitive cyclic anomalies, including every subgroup.
    cyclic = []
    for n in range(2, 61):
        for t in range(n):
            allowed = [h for h in range(1, n+1) if n % h == 0 and t % h == 0]
            ranks = sorted(n//h for h in allowed)
            expected = n//gcd(n,t)
            assert min(ranks) == expected
            cyclic.append(dict(n=n, cocycle=t, anomaly_order=expected,
                               admissible_subgroup_orders=allowed, ranks=ranks,
                               min_vacua=expected))
    restriction_checks = 0
    for n in range(2, 13):
        for t in range(n):
            for h in range(1, n+1):
                if n % h:
                    continue
                for a,b,c in product(range(h), repeat=3):
                    ambient = Q(t*(n//h)*a * (((n//h)*b+(n//h)*c)//n), n) % 1
                    restricted = Q(t*a*((b+c)//h), h) % 1
                    assert ambient == restricted
                    restriction_checks += 1
    save('cyclic_anomalies.json', dict(records=cyclic, exact_restriction_triples=restriction_checks,
         scope='All cyclic cocycles n<=60; restrictions checked directly n<=12.'))
    # These are restrictions/pullbacks of the above actual normalized cocycles.
    stack = []
    fiber = []
    for k in range(1, 6):
        spaces = binary_subspaces(k)
        allowed = [H for H in spaces if all(x.bit_count() % 2 == 0 for x in H)]
        assert max(map(len, allowed)) == 2**(k-1)
        stack.append(dict(k=k, group_order=2**k, min_vacua=2,
                          product_of_factor_minima=2**k,
                          diagonal_fiber_min_vacua=2 if k%2 else 1))
        # Shared first coordinate x of k hyperbolic planes: q=x*(sum y_i).
        form = lambda v: (v&1) * ((v>>1).bit_count()%2)
        spaces = binary_subspaces(k+1)
        allowed = [H for H in spaces if all(form(v) == 0 for v in H)]
        vmin = 2**(k+1)//max(map(len, allowed))
        assert vmin == 2
        fiber.append(dict(k=k, fiber_group_order=2**(k+1), min_vacua=vmin,
                          independent_min_vacua=2**k))
    save('products_fibers.json', dict(independent_type_I=stack,
         shared_coordinate_type_II=fiber,
         all_k_proofs={
           'type_I': 'sum x_i^2=(sum x_i)^2; kernel of parity has index 2, while anomaly is nonzero.',
           'hyperbolic_products': 'q=sum x_i*y_i has Witt index k; minimum index is 2^k.',
           'shared_coordinate_fiber': 'q=x*sum y_i has one hyperbolic plane and a (k-1)-dimensional radical; minimum index 2.',
           'diagonal_C2_fiber': 'Pullback of the sum of k anomalies is k*omega in H^3(C2,U(1)); minima alternate 2,1.',
           'asymptotic': 'Shared-coordinate/independent minimum ratio = 2^(1-k) -> 0. No extrapolation from a finite prefix.'}))


def su2_products(i, j, k):
    return range(abs(i-j), min(i+j, 2*k-i-j)+1, 2)


def graph_nimrep(k, edges, n):
    # int64 is exact here: entries and every matrix product are checked below.
    A = np.zeros((n,n), dtype=np.int64)
    for a,b in edges:
        A[a,b] = A[b,a] = 1
    mats = [np.eye(n, dtype=np.int64), A]
    for _ in range(1,k+1):
        mats.append(A @ mats[-1] - mats[-2])
    assert not np.any(mats[k+1])
    mats = mats[:k+1]
    max_entry = max(int(M.max()) for M in mats)
    assert max_entry < 100
    assert n*max_entry**2 < 2**63
    for M in mats:
        assert M.min() >= 0
        assert np.array_equal(M, M.T)
    for i,j in product(range(k+1), repeat=2):
        rhs = sum((mats[l] for l in su2_products(i,j,k)), np.zeros((n,n),dtype=np.int64))
        assert np.array_equal(mats[i] @ mats[j], rhs)
    return dict(level=k, rank=n, adjacency=A.tolist(), max_entry=max_entry,
                checked_fusion_pairs=(k+1)**2)


def ade_and_ty():
    rows = []
    for k in range(1, 31):
        n = k+1
        rec = graph_nimrep(k, [(i,i+1) for i in range(n-1)], n)
        rows.append(dict(name=f'A{n}', **rec))
        if k >= 4 and k % 2 == 0:
            n = k//2+2
            edges = [(i,i+1) for i in range(n-3)] + [(n-3,n-2),(n-3,n-1)]
            rows.append(dict(name=f'D{n}', **graph_nimrep(k, edges, n)))
    for name,k,arms in [('E6',10,[2,2,1]),('E7',16,[3,2,1]),('E8',28,[4,2,1])]:
        edges, nxt = [], 1
        for length in arms:
            last = 0
            for _ in range(length):
                edges.append((last,nxt)); last=nxt; nxt+=1
        rows.append(dict(name=name, **graph_nimrep(k, edges, nxt)))
    # No one- or two-vacuum Ising nimrep. Entries <= sqrt(2) imply <=1.
    candidates = []
    for n in (1,2):
        perms = [np.eye(n,dtype=np.int64)]
        if n == 2:
            perms.append(np.array([[0,1],[1,0]],dtype=np.int64))
        upper = list(combinations(range(n),2)) + [(i,i) for i in range(n)]
        trials = 0
        for P in perms:
            for entries in product(range(2),repeat=len(upper)):
                S = np.zeros((n,n),dtype=np.int64)
                for (i,j),e in zip(upper,entries): S[i,j]=S[j,i]=e
                trials += 1
                if np.array_equal(P@S,S) and np.array_equal(S@S,np.eye(n,dtype=np.int64)+P):
                    candidates.append([n,P.tolist(),S.tolist()])
        assert not candidates
    ty = []
    for p in list(sp.primerange(2, 62)):
        p=int(p); n=p+1
        X=np.zeros((n,n),dtype=np.int64)
        X[0,1:]=1; X[1:,0]=1
        Ps=[]
        for a in range(p):
            P=np.zeros((n,n),dtype=np.int64);P[0,0]=1
            for i in range(p):P[1+(i+a)%p,1+i]=1
            assert np.array_equal(P@X,X) and np.array_equal(X@P,X)
            Ps.append(P)
        assert np.array_equal(X@X,sum(Ps,np.zeros((n,n),dtype=np.int64)))
        possibilities=[]
        for s,t in product([1,p],repeat=2):
            if p%(s*t)==0 and isqrt(p//(s*t))**2==p//(s*t):
                possibilities.append([s,t,isqrt(p//(s*t))])
        assert min(s+t for s,t,b in possibilities)==p+1
        ty.append(dict(p=p, minimum_vacua=p+1, two_orbit_solutions=possibilities,
                       nimrep='regular star with p leaves', categorical_input='Standard TY construction'))
    save('ade_ty.json',dict(ADE=rows, ising_rank_below_3_solutions=candidates,
         TY_primes=ty,
         inputs='ADE module existence/classification and standard TY associators are cited inputs; full F symbols not solved.',
         F17=dict(C='SU(2)_4', vacua=[4,5], gcd=gcd(4,5), irrational_dimension='sqrt(3)')))


def minimal_model_labels(m):
    lab=set()
    for r in range(1,m):
        for s in range(1,m+1):
            lab.add(min((r,s),(m-r,m+1-s)))
    return sorted(lab)


def minimal_fuse(a,b,m):
    result=Counter()
    for r in su2_products(a[0]-1,b[0]-1,m-2):
        for s in su2_products(a[1]-1,b[1]-1,m-1):
            lab=(r+1,s+1)
            result[min(lab,(m-lab[0],m+1-lab[1]))]+=1
    return result


def minimal_h(r,s,m):
    return Q(((m+1)*r-m*s)**2-1,4*m*(m+1))


def cft_corpus():
    mini=[]
    for m in range(3,13):
        lab=minimal_model_labels(m)
        fib=[]
        for a in lab:
            if a!=(1,1) and minimal_fuse(a,a,m)==Counter({(1,1):1,a:1}): fib.append(a)
        mini.append(dict(m=m,c=Q(1)-Q(6,m*(m+1)),
                         fields=[dict(label=a,h=minimal_h(*a,m)) for a in lab],
                         Fibonacci_generators=fib))
    assert not mini[0]['Fibonacci_generators']
    assert (1,3) in mini[1]['Fibonacci_generators']
    assert minimal_h(2,1,4)*2==Q(7,8)
    phi=(1+sp.sqrt(5))/2
    s_eigenvalue=sp.simplify(sp.sin(3*sp.pi/5)/sp.sin(sp.pi/5))
    assert sp.simplify(s_eigenvalue-phi)==0
    circle=[]
    for n in range(2,17):
        for r in [Q(1,8),Q(1,4),Q(1,2),Q(1),Q(2),Q(4),Q(8)]:
            charged=min(r*r,1/(r*r))/2
            twisted=(r*r+1/(r*r))/(2*n*n)
            # Oscillators are neutral and nonnegative. Nearest shifted integers minimize separately.
            explicit=min((Q(a,1)+Q(1,n))**2/(2*r*r)
                         +(Q(b,1)+Q(1,n))**2*r*r/2
                         for a,b in product(range(-2,3),repeat=2))
            assert explicit==twisted
            direct=min(Q(a*a,1)/(2*r*r)+Q(b*b,1)*r*r/2
                       for a,b in product(range(-3,4),repeat=2) if (a+b)%n)
            assert direct==charged
            assert charged*twisted<=Q(1,2*n*n)
            circle.append(dict(n=n,R=r,c=1,anomaly=1,min_vacua=n,
                               charged_gap=charged,generator_twisted_gap=twisted,
                               gap_product=charged*twisted))
    # E8 roots in doubled coordinates: norm^2 is sum(v_i^2)/4.
    roots=[]
    for i,j in combinations(range(8),2):
        for a,b in product([-2,2],repeat=2):
            v=[0]*8;v[i]=a;v[j]=b;roots.append(tuple(v))
    for v in product([-1,1],repeat=8):
        if sum(x<0 for x in v)%2==0:roots.append(v)
    assert len(set(roots))==240
    assert all(sum(x*x for x in v)==8 for v in roots)
    # alpha=e1-e2. alpha/2 is the shift, (alpha/2)^2/2=1/4.
    charges=Counter((v[0]-v[1])//2 % 2 for v in roots)
    assert charges==Counter({0:128,1:112})
    e8=dict(c=8, roots=240, even_roots=128,odd_roots=112,
            even_weight_one_states=136,odd_weight_one_states=112,
            shift_norm_squared=Q(1,2),twist_spin=Q(1,4),anomaly_C2=1,
            first_charged_scalar_dimension=2,
            construction='Full diagonal E8_1 lattice CFT; order-two root shift acts on the left only.')
    # Cyclic permutation twist: Schwarzian vacuum energy c0*(N-1/N)/24.
    c0,N=32,3
    perm_twist=Q(c0,24)*(N-Q(1,N))
    # Weight-two consistency check for the cited BW32 orbifold construction.
    # The rootless rank-32 even-unimodular theta series is E4^4-960*E4*Delta.
    kissing=4*2160+6*240**2-960*(240-24)
    assert kissing==146880
    fixed_weight_two=32*33//2+kissing//2
    twisted_ground_multiplicity=2**16
    seed_weight_two=fixed_weight_two+twisted_ground_multiplicity
    # Independently: chi=(E4/eta^8)*(j-992), with zero weight-one coefficient.
    assert 248+744-992==0
    assert seed_weight_two==4124+248*(744-992)+196884==139504
    perm=dict(seed_c=c0,seed_min_weight=2,N=N,c=N*c0,
              seed_weight_one=0,seed_weight_two=seed_weight_two,
              lattice_norm_four_vectors=kissing,
              fixed_weight_two=fixed_weight_two,
              twisted_ground_multiplicity=twisted_ground_multiplicity,
              twisted_gap=perm_twist,charged_gap=2,
              anomaly=int(N*N*perm_twist)%N,
              product=2*perm_twist, proposed_upper=Q(N*c0,2*N*N),
              existence_grade='CITED_CONSTRUCTION_NOT_REBUILT',
              seed='Holomorphic Z2 orbifold of a rootless even unimodular rank-32 lattice VOA, e.g. BW32.',
              dependency='Lattice existence, holomorphic orbifold theorem, and cyclic permutation twisted-module construction.')
    assert perm['anomaly']==2 and perm['product']>perm['proposed_upper']
    wzw=[]
    for k in range(1,102,2):
        h=lambda j:Q(j*(j+2),4*(k+2))
        charged=min(2*h(j) for j in range(1,k+1,2))
        twisted=min(h(j)+h(k-j) for j in range(k+1))
        c=Q(3*k,k+2)
        assert charged==Q(3,2*(k+2))
        assert twisted==Q(k*k+4*k+1,8*(k+2))
        assert charged*twisted<=c/8
        wzw.append(dict(level=k,c=c,anomalous_center='C2',charged_gap=charged,
                        twisted_gap=twisted,product=charged*twisted,trial_bound=c/8))
    ising_powers=[dict(k=k,c=Q(k,2),TY_group_order=2**k,duality_dimension_squared=2**k,
                       charged_gap=Q(1,8),proposed_upper=Q(1,2**(k+1))) for k in range(1,31)]
    cardy=[dict(N=n,c=Q(3,2),invariant_elementary_Cardy_boundaries=2*n,
                 symmetry='Ising spin flip, identity on U(1)_(2N)',
                 neutral_spectator_chiral_rank=2*n) for n in range(1,61)]
    orbifold=dict(N=2,R=1,orbifold_R=Q(1,2),original_gap=Q(1,2),orbifold_gap=Q(1,8),
                  selfdual_R_squared=2,
                  convention='Delta_(m,w)=(m^2/R^2+w^2 R^2)/2; shift orbifold R->R/N; T duality R->1/R.')
    save('cft.json',dict(minimal_models=mini,circle=circle,E8=e8,SU2_odd_WZW=wzw,
         permutation_orbifold=perm,Ising_tensor_powers=ising_powers,
         invariant_Cardy_boundaries=cardy,shift_orbifold=orbifold,
         tricritical_Fibonacci=dict(c=Q(7,10),generator=[1,3],invariant_field=[2,1],
             invariant_field_dimension=Q(7,8),defect_eigenvalue=str(phi),
             c_min_certificate='Unitary c<1 Virasoro classification plus complete Ising defect category; cited input.')))


def run():
    pointed_phases()
    ade_and_ty()
    cft_corpus()
    save('symmetry_status.json',dict(status='PASS',arithmetic='integers, fractions, symbolic radicals',
         categorical_scope='Named constructions and classification inputs; not generic categorical existence certificates.'))


if __name__=='__main__':
    run()
    print('Symmetry certificates: PASS')
