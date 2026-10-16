"""Exact physical-mechanism tests, including non-modular-data diagnostics."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import gcd
from pathlib import Path
import json

import sympy as sp

from exact_groups import symmetric, dihedral, dicyclic, double_data
from run_groups import save


def ms_labels(p, q, t):
    unseen, reps = set(range(1,q)), []
    while unseen:
        r = min(unseen)
        reps.append(r)
        unseen -= {r*pow(t,j,q) % q for j in range(p)}
    labels = [('i',j) for j in range(p)] + [('I',r) for r in reps]
    labels += [('A',r,m) for r in reps for m in range(q)]
    labels += [('B',k,n) for k in range(1,p) for n in range(p)]
    return labels, reps


def ms_s(p,q,t,u,x,y):
    """Unnormalized S, i.e. |G| S, as a sparse exact root-of-unity sum.

    Formula for C_q : C_p with the H^3(C_p) class u inflated to G.
    All phases use conductor q*p^2. Dictionary equality is sufficient in
    the checked relabelling (no approximate roots or polynomial rounding).
    """
    order = {'i':0,'I':1,'A':2,'B':3}
    if order[x[0]] > order[y[0]]:
        x,y = y,x
    conductor = q*p*p
    def phase(c,exponent):
        e = (exponent % 1)*conductor
        assert e.denominator == 1
        return {int(e): c}
    def summation(c,exponents):
        out = Counter()
        for z in exponents:
            out.update(phase(c,z))
        return dict(out)
    types = x[0]+y[0]
    if types == 'ii': return {0:1}
    if types == 'iI': return {0:p}
    if types == 'II': return {0:p*p}
    if types == 'iA': return {0:p}
    if types == 'iB': return phase(q,F(-x[1]*y[1],p))
    if types in ['IB','AB']: return {}
    if types == 'IA':
        return summation(p,[F(-x[1]*y[1]*pow(t,j,q),q) for j in range(p)])
    if types == 'AA':
        return summation(p,[F(-(x[1]*y[2]*pow(t,j,q)+y[1]*x[2]*pow(t,-j,q)),q)
                            for j in range(p)])
    if types == 'BB':
        k,n,l,m = x[1],x[2],y[1],y[2]
        return phase(q,F(-(2*u*k*l+p*(n*l+m*k)),p*p))
    raise AssertionError(types)


def ms_twist(p,q,u,x):
    if x[0] in ['i','I']: return F(0)
    if x[0] == 'A': return F(x[1]*x[2],q) % 1
    return F(p*x[2]*x[1]+u*x[1]**2,p*p) % 1


def borromean_abi(p,q,t,r,m,k,s):
    """Trace of (sigma_1 sigma_2^-1)^3 on A(r,m),B(k,0),I(s).

    One B-flux strand, with the other two in the normal C_q sector, makes
    every inflated associator contribution trivial. B is acted on only by
    C_q, so its projective centralizer phase is also 1. The trace is exact
    as a polynomial in zeta_q and independent of u.
    """
    objs = [('A',r,m), ('B',k,0), ('I',s)]
    sizes = [p,q,p]
    def flux(o,i):
        if o[0] == 'A': return (o[1]*pow(t,i,q) % q,0)
        if o[0] == 'B': return ((1-pow(t,o[1],q))*i % q,o[1])
        return (0,0)
    def inverse(h):
        a,b = h
        return (-pow(t,-b,q)*a % q, -b % p)
    def action(o,h,i):
        a,b = h
        if o[0] == 'B':
            assert b == 0, 'An omitted projective B phase would be required'
            return ((a+pow(t,b,q)*i) % q,0)
        new = (i+b) % p
        char = o[2] if o[0] == 'A' else o[1]
        return new, char*pow(t,-new,q)*a % q
    counts = Counter()
    for initial in product(*(range(n) for n in sizes)):
        os, indices, exponent = list(objs), list(initial), 0
        for site,sign in [(0,1),(1,-1)]*3:
            x,y = os[site:site+2]
            i,j = indices[site:site+2]
            if sign == 1:
                newj,c = action(y,flux(x,i),j)
                indices[site:site+2] = [newj,i]
            else:
                newi,c = action(x,inverse(flux(y,j)),i)
                indices[site:site+2] = [j,newi]
            os[site:site+2] = [y,x]
            exponent = (exponent+c) % q
        assert os == objs
        if tuple(indices) == initial:
            counts[exponent] += 1
    # For prime q, 1+z+...+z^(q-1) is the only relation of degree <=q-1.
    coeffs = [counts[i]-counts[q-1] for i in range(q-1)]
    return coeffs


def modular_tomography():
    p,q,t,u,v,multiplier = 5,11,3,1,4,2
    labels,reps = ms_labels(p,q,t)
    def relabel(x):
        if x[0] == 'i': return ('i',x[1]*pow(multiplier,-1,p) % p)
        if x[0] != 'B': return x
        k,n = x[1:]
        l = multiplier*k % p
        numerator = p*n*k+u*k*k-v*l*l
        assert numerator % p == 0
        return ('B',l,(numerator//p)*pow(l,-1,p) % p)
    mapping = {x:relabel(x) for x in labels}
    assert set(mapping.values()) == set(labels)
    for x in labels:
        assert ms_twist(p,q,u,x) == ms_twist(p,q,v,mapping[x])
        for y in labels:
            assert ms_s(p,q,t,u,x,y) == ms_s(p,q,t,v,mapping[x],mapping[y]), (x,y)
    dims = [ms_s(p,q,t,u,('i',0),x).get(0) for x in labels]
    assert sum(d*d for d in dims) == (p*q)**2
    witnesses = []
    for r,s,k in product(reps,reps,range(1,p)):
        a = borromean_abi(p,q,t,r,0,k,s)
        b = borromean_abi(p,q,t,r,0,mapping[('B',k,0)][1],s)
        if a != b:
            witnesses.append({'A':[r,0],'I':s,'B_k':k,
                              'mapped_B':mapping[('B',k,0)],
                              'trace_u1_coefficients_zeta11':a,
                              'trace_u4_after_mapping_coefficients_zeta11':b})
    assert witnesses
    save('modular_tomography.json', {
        'G':'C11:C5, b a b^-1 = a^3', 'twists':[u,v], 'rank':len(labels),
        'S_equal_entries':len(labels)**2, 'T_equal_entries':len(labels),
        'dimension_histogram':dict(Counter(dims)),
        'mapping':[[list(x),list(mapping[x])] for x in labels],
        'borromean_witnesses':witnesses,
        'scope':'Exact S,T equality and one family of colored Borromean traces; '
                'exclusion of every possible S,T relabelling uses the cited theorem.'})


def twist_cyclic(n,k,a,b):
    return (F(k*a*a,n*n)+F(a*b,n)) % 1


def fuse_cyclic(n,k,x,y):
    return ((x[0]+y[0]) % n, (x[1]+y[1]+2*k*((x[0]+y[0])//n)) % n)


def twisted_cyclic():
    rows, magnetic = [], []
    for n in range(2,21):
        for k in range(n):
            twists = Counter(str(twist_cyclic(n,k,a,b)) for a,b in product(range(n),repeat=2))
            rows.append({'n':n,'k':k,'rank':n*n,'twist_exponents':dict(twists)})
            for m in range(2,n+1):
                if n % m: continue
                flux = n//m
                lifts = []
                for b in range(n):
                    x, power = (flux,b), (0,0)
                    for _ in range(m): power = fuse_cyclic(n,k,power,x)
                    if power == (0,0) and twist_cyclic(n,k,*x) == 0:
                        lifts.append(x)
                inflated = {m*m*j % n for j in range(n//m)}
                assert bool(lifts) == (k in inflated), (n,k,m,lifts,inflated)
                magnetic.append({'n':n,'k':k,'N_order':m,'restriction_zero':k % m == 0,
                                 'inflated_from_quotient':k in inflated,
                                 'bosonic_order_m_lifts':lifts})
    witness = next(r for r in magnetic if (r['n'],r['k'],r['N_order']) == (4,2,2))
    assert witness['restriction_zero'] and not witness['bosonic_order_m_lifts']
    lift_table = []
    for b in range(4):
        lift_table.append({'x':[2,b], 'twist':str(twist_cyclic(4,2,2,b)),
                           'square':fuse_cyclic(4,2,(2,b),(2,b))})
    a = next(r for r in rows if r['n'] == 3 and r['k'] == 1)
    b = next(r for r in rows if r['n'] == 3 and r['k'] == 2)
    conjugate = Counter()
    for z,count in a['twist_exponents'].items(): conjugate[str(-F(z) % 1)] += count
    assert dict(conjugate) == b['twist_exponents']
    assert a['twist_exponents'] != b['twist_exponents']
    save('twisted_cyclic.json', {'doubles':rows,'magnetic_descent':magnetic,
          'C4_class2_N2_witness':lift_table, 'mirror_pair_C3':[a,b]})


def entropy_and_measurement():
    d8,q8,s3 = (double_data(g) for g in [dihedral(4),dicyclic(2),symmetric(3)])
    assert d8['dimension_histogram'] == q8['dimension_histogram'] == {1:8,2:14}
    # Twists of noncentral classes are obtained by restricting the four
    # 1-dimensional centralizer characters to the representative.
    def twists_order8(g):
        result = Counter({(1,'0'):8,(2,'0'):1,(2,'1/2'):1})
        for cl in g.conjugacy_classes():
            if len(cl) == 1: continue
            a, z, order = cl[0],g.e,0
            while True:
                z = int(g.T[z,a]); order += 1
                if z == g.e: break
            for j in range(order): result[(2,str(F(j,order)))] += 4//order
        return [{'dimension':d,'twist_exponent':z,'count':c} for (d,z),c in sorted(result.items())]
    dt,qt = twists_order8(dihedral(4)),twists_order8(dicyclic(2))
    assert dt != qt
    phi = (1+sp.sqrt(5))/2
    collision_parent = F(s3['dimension_fourth_moment'],36**2)
    assert collision_parent == F(19,108)
    assert collision_parent > F(1,9)
    overlap_power = sp.expand(((2+sp.sqrt(3))/4)**4)
    assert overlap_power == (97+56*sp.sqrt(3))/256
    # cos(pi/12)^8 > 3/4: 56 sqrt(3) > 95, certified by integer squaring.
    assert 56**2*3 > 95**2
    g = symmetric(3)
    s = sp.Matrix([[0,1,0],[1,0,0],[0,0,1]])
    t = sp.Matrix([[1,0,0],[0,0,1],[0,1,0]])
    P,Q = (sp.eye(3)+s)/2,(sp.eye(3)+t)/2
    K = P*Q*P
    unit,other = sp.Matrix([1,1,1]),sp.Matrix([1,1,-2])
    assert K*unit == unit and K*other == other/4
    init = sp.Matrix([1,1,0])
    states = []
    for n in [0,1,2,3,10]:
        raw = K**n*init
        expected = sp.Rational(2,3)*unit+sp.Rational(1,3)*sp.Rational(1,4)**n*other
        assert raw == expected
        states.append({'rounds':n,'unnormalized_state':[str(x) for x in raw],
                       'success_probability':str((raw.dot(raw))/init.dot(init))})
    # E8: chain 0--1--2--3--4--5--6, extra leaf 7 at 2.
    e8 = 2*sp.eye(8)
    for a,b in [(i,i+1) for i in range(6)]+[(2,7)]:
        e8[a,b] = e8[b,a] = -1
    minors = [int(e8[:i,:i].det()) for i in range(1,9)]
    assert all(x>0 for x in minors) and e8.det() == 1
    save('measurement_entropy.json', {
        'D02': {'dimension_histogram':d8['dimension_histogram'],'D8_twists':dt,'Q8_twists':qt,
                'Z_g':'8*64^(g-1)+14*16^(g-1)',
                'Plancherel_probabilities':{'1/64':8,'1/16':14}},
        'D03': {'weighted_fringe_Gram':'delta_ac/(d_a*d_c)',
                'identity_uses':'p_b=d_b^2/Dim(C), M_ab=sqrt(Dim(C))*S_ab/(d_a*d_b); S S*=I'},
        'D04': {'Fibonacci_M_tau_tau':str(sp.simplify(-1/phi**2)),
                'shared_plus_probability':str(sp.simplify((1-1/phi**2)/2)),
                'all_finite_histories':'At each nontrivial Ramsey probe, the two conditional distributions have common support.'},
        'D05': {'category':'U(1)_12, q(a)=exp(pi*i*a^2/12)', 'rank':12,
                'shots':4,'squared_pointer_overlap_power':str(overlap_power),
                'comparison':'(97+56 sqrt(3))/256 > 3/4',
                'minimum_shots_asymptotic':'log(4/3)*n^2/pi^2 + O(1)'},
        'D06': {'parent':'D(S3)','child':'D(C3)','A':'Fun(S3/C3)',
                'collision_parent':str(collision_parent),'collision_child':'1/9',
                'H2_parent':'log(108/19)','H2_child':'log(9)'},
        'D07': {'group':'S3','conjugacy_classes':3,'fixed_operator_algebra_dimension':11,
                'noiseless_block':'M_3(C) on the three invariant class sums'},
        'D08': {'K':[[str(x) for x in row] for row in K.tolist()],
                'eigenvalues':['1','1/4','0'],'states':states},
        'D14': {'E8_Cartan':[[int(x) for x in row] for row in e8.tolist()],'determinant':1,'leading_principal_minors':minors,
                'signature':8,'anyon_rank':1,'thermal_c_shift':8},
        'D15': {'category':'Vec_C2','relative_product':'Vec tensor_{Vec_C2} Vec = Rep(C2)',
                'input_module_ranks':[1,1],'output_rank':2}})


def boundary_intersections():
    def span(gens):
        vals = {0}
        for x in gens: vals |= {v ^ x for v in list(vals)}
        return vals
    # Binary encoding x0,x1,x2,z0,z1,z2.
    e1,e2,e3,f1,f2,f3 = [1<<i for i in range(6)]
    A=span([e1,e2,e3]); B=span([e1,f2,f3])
    C=span([e1,e2^f3,e3^f2]); D=span([f1,e2,f3])
    def q(v): return ((v & 7) & (v >> 3)).bit_count() % 2
    for L in [A,B,C,D]:
        assert len(L) == 8 and all(q(x) == 0 for x in L)
    assert [len(A&B),len(A&C),len(B&C)] == [2,2,2]
    assert [len(A&B),len(A&D),len(B&D)] == [2,2,2]
    assert len(A&B&C) == 2 and len(A&B&D) == 1
    save('boundary_intersections.json', {'A':sorted(A),'B':sorted(B),'C':sorted(C),'D':sorted(D),
         'pairwise_counts_both':[2,2,2],'triple_counts':[2,1],
         'k_fold_products':{'diagonal_annulus':'8^k','off_diagonal_annulus':'2^k',
                            'triple_counts':['2^k','1']},
         'observable':'Number of bulk simple charges absorbable at all three boundaries; not asserted to be a junction Hilbert-space dimension.'})


if __name__ == '__main__':
    modular_tomography()
    print('S,T and Borromean checks complete',flush=True)
    twisted_cyclic()
    print('twisted cyclic checks complete',flush=True)
    entropy_and_measurement()
    boundary_intersections()
    print('measurement, entropy and wall checks complete',flush=True)
