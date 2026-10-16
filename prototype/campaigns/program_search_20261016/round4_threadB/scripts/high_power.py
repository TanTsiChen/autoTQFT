"""Exact shared-quotient controls and unbounded boundary genus thresholds."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb

import numpy as np
import sympy as sp

from exact_groups import dihedral
from run_groups import save


def parity_counts():
    g = dihedral(20)
    parity = [a % 2 for a,b in g.elements]
    n1,n2,nstar = Counter(),Counter(),Counter()
    for c in range(g.n):
        cent = g.centralizer(c)
        commutators = Counter()
        for a,b in product(cent,repeat=2):
            key = (parity[a],parity[b],parity[c])
            nstar[key] += 1
            if g.com[a,b]: n1[key] += 1
            comm = int(g.T[g.T[g.T[a,b],g.inv[a]],g.inv[b]])
            commutators[(comm,parity[a],parity[b])] += 1
        for (z,pa,pb),v in commutators.items():
            for (w,pc,pd),r in commutators.items():
                if g.T[z,w] == g.e:
                    n2[(pa,pb,pc,pd,parity[c])] += v*r
    def hom_value(counts,k,base_order):
        return Fraction(sum(v**k for v in counts.values()),base_order)
    child1,child2 = n1[(0,0,0)]//20,n2[(0,0,0,0,0)]//20
    assert child1 == 64
    first = None
    samples = []
    for k in range(1,41):
        order = 2*20**k
        c1,c2 = hom_value(n1,k,order),hom_value(n2,k,order)
        assert c1.denominator == c2.denominator == 1
        delta = c2*child1**k-c1*child2**k
        # Independently confirm the closed expression supplied in the lesson.
        formula = 2**(8*k-1)*(15*1600**k+16*1252**k-7*1651**k)
        assert delta == formula
        if delta < 0 and first is None: first = k
        if k in [1,2,24,25,40]:
            samples.append({'k':k,'group_order':order,'parent_rank':int(c1),
                            'child_rank':child1**k,'delta':int(delta),
                            'conjugation_fixed_algebra_dimension':int(hom_value(nstar,k,order))})
    assert first == 25
    assert max([1600,1252,1651]) == 1651
    def as_rows(counts):
        return [{'parity':list(key),'homs':value} for key,value in sorted(counts.items())]
    save('fiber_products.json', {
        'base':'Dih(20), order 40, pi(r)=1, pi(s)=0; kernel order 20',
        'N_genus1':as_rows(n1),'N_genus2':as_rows(n2),
        'N_conjugation_twirl':as_rows(nstar),
        'kernel_Z1':child1,'kernel_Z2':child2,'first_negative_k':first,
        'samples':samples,
        'all_k_formula':'Delta=2^(8k-1)*(15*1600^k+16*1252^k-7*1651^k)',
        'asymptotic':'Delta/(2^(8k-1)*1651^k) -> -7',
        'grading':'Replay control for the old kill; NOT a new card or new result.'})


def rank_mod(matrix,p):
    a = [list(map(lambda x:int(x) % p,row)) for row in matrix]
    r,cols = 0,len(a[0])
    for c in range(cols):
        pivot = next((i for i in range(r,len(a)) if a[i][c]),None)
        if pivot is None: continue
        a[r],a[pivot] = a[pivot],a[r]
        inv = pow(a[r][c],-1,p)
        a[r] = [(x*inv) % p for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][c]:
                v = a[i][c]
                a[i] = [(x-v*y) % p for x,y in zip(a[i],a[r])]
        r += 1
        if r == len(a): break
    return r


def genus_threshold(p,m,exhaustive=False):
    d = 2*m
    pairs = list(combinations(range(d),2))
    omega = np.array([int(j == i+1 and i % 2 == 0) for i,j in pairs],dtype=np.int64)
    def wedge(v,w):
        return np.array([(int(v[i])*int(w[j])-int(v[j])*int(w[i])) % p for i,j in pairs])
    def alternating_matrix(w):
        mat = [[0]*d for _ in range(d)]
        for x,(i,j) in zip(w,pairs):
            mat[i][j],mat[j][i] = int(x) % p,-int(x) % p
        return mat
    ranks = [rank_mod(alternating_matrix(c*omega),p) for c in range(1,p)]
    assert ranks == [d]*(p-1)
    # Projection Lambda^2(V) -> W kills the line Omega, with Omega[0]=1.
    def project(w): return (w-w[0]*omega)[1:] % p
    witnesses = []
    for i in range(m):
        v,w = np.eye(d,dtype=np.int64)[2*i:2*i+2]
        witnesses.append(wedge(v,w))
    total = sum(witnesses)
    assert np.array_equal(total,omega) and not np.any(project(total))
    assert int(total[0]) == 1
    exhaustive_count = None
    if exhaustive:
        vectors = np.array(list(product(range(p),repeat=d)),dtype=np.int64)
        count = 0
        for v in vectors:
            for w in vectors:
                z = wedge(v,w)
                if not np.any(project(z)):
                    count += 1
                    assert not np.any(z), 'A nonzero decomposable multiple of Omega'
        # Ordered dependent pairs in F_p^d.
        assert count == p**d+(p**d-1)*p
        exhaustive_count = count
    return {'p':p,'m':m,'V_dimension':d,'W_dimension':comb(d,2)-1,
            'group_order':p**(d+comb(d,2)-1), 'Omega':omega.tolist(),
            'nonzero_Omega_ranks':ranks,'first_detecting_genus':m,
            'handle_wedges':[w.tolist() for w in witnesses],
            'surface_relation_projection':project(total).tolist(),
            'surface_phase_exponent':1,'torus_commuting_vector_pairs':exhaustive_count,
            'distinct_selected_boundary_cocycles':p,
            'proof_lower_bound':'rank(sum_{i=1}^g v_i wedge w_i) <= 2g; rank(c Omega)=2m for c!=0'}


def boundary_cocycles():
    # Universal polynomial certificate of the two-cocycle identity before
    # reduction modulo p; projection and every wedge coordinate inherit it.
    v0,v1,w0,w1,u0,u1 = sp.symbols('v0 v1 w0 w1 u0 u1')
    def bilinear(a,b,c,d): return a*d-b*c
    identity = sp.expand(bilinear(v0,v1,w0,w1)
                         +bilinear(v0+w0,v1+w1,u0,u1)
                         -bilinear(w0,w1,u0,u1)
                         -bilinear(v0,v1,w0+u0,w1+u1))
    assert identity == 0
    examples = [genus_threshold(3,2,True),genus_threshold(3,3),
                genus_threshold(5,2,True),genus_threshold(3,4),genus_threshold(7,3)]
    product_rows = []
    for p,m,k in [(3,2,1),(3,2,2),(3,2,25),(3,3,100),(5,2,100)]:
        w = comb(2*m,2)-1
        product_rows.append({'p':p,'m':m,'k':k,
            'independent_product_boundary_labels':p**k,
            'shared_abelianization_distinct_pullback_classes':p,
            'shared_abelianization_label_kernel_size':p**(k-1),
            'product_group_order_exponent':k*(2*m+w),
            'fiber_group_order_exponent':2*m+k*w,
            'first_detecting_genus_both':m})
    save('boundary_genus.json', {
       'definition':'V=F_p^(2m), W=Lambda^2(V)/<Omega>; G=V x W with (v,z)(w,t)=(v+w,z+t+(1/2)pi(v wedge w))',
       'cocycle':'psi_t((v,z),(w,tprime)) = zeta_p^(t*inverse(2 mod p)*(v0*w1-v1*w0))',
       'surface_response':'exp(2*pi*i*t*sum_i(v_i wedge w_i)_01/p)',
       'universal_bilinear_cocycle_identity':int(identity),
       'examples':examples,'high_power_examples':product_rows,
       'all_k_product':'p^k selected cohomology classes, first detecting genus m',
       'all_k_fiber':'Over the shared quotient V, pullbacks depend only on sum(t_i) mod p; p distinct classes, kernel p^(k-1)',
       'scope':'Labeled background-holonomy responses of fixed-bulk Vec_G module categories; not unlabelled partition-function completeness.'})


def fringe_gram():
    a = sp.Matrix([[1,1,2,3,3,2,2,2],[1,1,2,-3,-3,2,2,2],
       [2,2,4,0,0,-2,-2,-2],[3,-3,0,3,-3,0,0,0],[3,-3,0,-3,3,0,0,0],
       [2,2,-2,0,0,4,-2,-2],[2,2,-2,0,0,-2,-2,4],[2,2,-2,0,0,-2,4,-2]])
    assert a*a.T == 36*sp.eye(8)
    ds = [1,1,2,3,3,2,2,2]
    vis = sp.diag(*[sp.Rational(1,d) for d in ds])*a*sp.diag(*[sp.Rational(1,d) for d in ds])
    p = sp.diag(*[sp.Rational(d*d,36) for d in ds])
    gram = vis*p*vis.T
    assert gram == sp.diag(*[sp.Rational(1,d*d) for d in ds])
    save('fringe_gram.json', {'example':'D(S3)','unnormalized_S':[[int(x) for x in row] for row in a.tolist()],
          'Gram_diagonal':[str(x) for x in gram.diagonal()], 'grade':'exact modular-data identity'})


if __name__ == '__main__':
    parity_counts()
    print('shared-parity fiber-product control complete',flush=True)
    boundary_cocycles()
    print('boundary genus and high-power checks complete',flush=True)
    fringe_gram()
