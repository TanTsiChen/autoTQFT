"""Exact budgets, a second compensated Z3 family, and a diagonal neighbour."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
from binary_algebra import span, nullspace

ROOT=Path(__file__).resolve().parents[1]
budgets=[]
for c in (32,40):
    for name,charge in [('A1,2',F(3,2)),('C4,1',F(6)),('C2,1',F(5,2)),('D4,2',F(7))]:
        for e in range(c//8+1):
            n=F(c-8*e)/charge
            if n>0 and n.denominator==1:
                budgets.append(dict(c=c,factor=name,n=int(n),E8_spectators=e,
                    splitting='Every conformal E8,1 factor splits as a holomorphic tensor factor',
                    existence='known' if (name in ('A1,2','C4,1') or (name=='C2,1' and c==40)) else 'unresolved'))
assert [(b['c'],b['n'],b['E8_spectators']) for b in budgets if b['factor']=='C4,1']==[(32,4,1),(40,4,2)]
assert not [b for b in budgets if b['factor']=='D4,2']

# E8 roots in coordinates scaled by two.
roots=[]
for i in range(8):
    for j in range(i):
        for a,b in product((-2,2),repeat=2):
            r=[0]*8;r[i]=a;r[j]=b;roots.append(tuple(r))
roots += [s for s in product((-1,1),repeat=8) if sum(s)%4==0]
assert len(set(roots))==240
# Exhaust E8/3E8 via all norm <=8 vectors and simple-root reflections.
basis2=[(1,-1,-1,-1,-1,-1,-1,1),(2,2,0,0,0,0,0,0),(-2,2,0,0,0,0,0,0)]
for j in range(1,6):
    b=[0]*8;b[j]=-2;b[j+1]=2;basis2.append(tuple(b))
G=[[sum(x*y for x,y in zip(a,b))//4 for b in basis2] for a in basis2]
mat=[[F(x) for x in row] for row in G];det=F(1)
for j in range(8):
    pivot=next(i for i in range(j,8) if mat[i][j])
    if pivot!=j:mat[j],mat[pivot]=mat[pivot],mat[j];det=-det
    v=mat[j][j];det*=v
    for i in range(j+1,8):
        f=mat[i][j]/v
        mat[i]=[a-f*b for a,b in zip(mat[i],mat[j])]
assert det==1
cosets={}
def visit(prefix,square,allowed):
    if len(prefix)==8:
        if sum(prefix)%4:return
        key=tuple((sum(x*y for x,y in zip(prefix,b))//4)%3 for b in basis2)
        assert all(sum(x*y for x,y in zip(prefix,b))%4==0 for b in basis2)
        norm=square//4
        if key not in cosets or norm<cosets[key]['norm']:
            cosets[key]=dict(norm=norm,multiplicity=1,representative=prefix)
        elif norm==cosets[key]['norm']:cosets[key]['multiplicity']+=1
        return
    for x in allowed:
        if square+x*x<=32:visit(prefix+(x,),square+x*x,allowed)
visit((),0,(-4,-2,0,2,4))
visit((),0,(-5,-3,-1,1,3,5))
assert len(cosets)==3**8
unseen=set(cosets);weyl=[]
while unseen:
    seed=min(unseen);orbit={seed};todo=[seed]
    while todo:
        p=todo.pop()
        for i in range(8):
            v=tuple((p[j]-p[i]*G[i][j])%3 for j in range(8))
            if v not in orbit:orbit.add(v);todo.append(v)
    unseen-=orbit
    norms={cosets[v]['norm'] for v in orbit};mults={cosets[v]['multiplicity'] for v in orbit}
    assert len(norms)==len(mults)==1
    rep=cosets[seed]['representative']
    fixed_count=sum(sum(x*y for x,y in zip(rep,r))%12==0 for r in roots)
    weyl.append(dict(minimum_norm=norms.pop(),size=len(orbit),minimum_multiplicity=mults.pop(),
                     fixed_roots=fixed_count,representative_scaled_by_two=rep))
weyl.sort(key=lambda w:w['minimum_norm'])
assert [(w['minimum_norm'],w['size'],w['fixed_roots']) for w in weyl]==[
    (0,1,240),(2,240,126),(4,2160,84),(6,2240,78),(8,1920,72)]
lam=(1,1,1,1,1,1,1,-1)
assert sum(lam)%2==0 and sum(a*a for a in lam)==8
dot=lambda r:sum(a*b for a,b in zip(lam,r))//2
hist=Counter(map(dot,roots));fixed=[r for r in roots if dot(r)%3==0]
assert len(fixed)==72 and hist[3]==8
# Norm (lambda - 3 alpha)^2 for every root alpha. Non-roots have
# norm >=4, and 6-sqrt(8)>sqrt(8), so cannot improve the norm-eight minimum.
norms=[8+18-6*dot(r) for r in roots]
assert min(norms)==8
assert F(8,9)+F(8,18)==F(4,3)
assert 32-(F(3*248,33)+8)==F(16,11)
z3=[]
for u in (0,1):
    z3.append(dict(c=32+8*u,shift=lam,shift_norm=8,
       construction='E8 three-cycle times exp(2 pi i lambda_0/3), with E8 spectators',
       V1='E8,3 + A8,1'+(' + E8,1' if u else ''),
       fixed_roots_last_factor=72,shift_ground_multiplicity=9,
       twisted_lowest_weight='4/3',new_weight_one_vectors=0,
       affine_coset_central_charge='16/11',
       connected_rank_lower=9+5*u,connected_rank_upper=10+5*u,
       full_rank_upper=11+5*u,exact_full_rank=None,
       full_bound_reason='2-local inner group embeds with its anomaly in E8^(2+u); outer image at most C2; pointwise kernel modulo inner group has odd order'))

order3_c40=[]
for a in (0,2,4,6,8):
    for b in (0,2,4,6,8):
        if a>b or (8+(a+b)//2)%3:continue
        rho=F(8,9)+F(a+b,18)
        order3_c40.append((a,b,rho))
assert [(a,b) for a,b,rho in order3_c40]==[(0,2),(0,8),(2,6),(4,4),(6,8)]
more_z3=[]
for (a,b),v1,dim,outer in [
    ((2,6),'E8,3 + E7,1 + E6,1 + A2,1 + C',468,3),
    ((4,4),'E8,3 + D7,1^2 + C^2',432,4),
    ((6,8),'E8,3 + E6,1 + A2,1 + A8,1',414,3)]:
    rho=F(8,9)+F(a+b,18);assert rho>1
    more_z3.append(dict(c=40,shift_minimum_norms=[a,b],twisted_lowest_weight=str(rho),
       V1=v1,V1_dimension=dim,new_weight_one_vectors=0,
       affine_plus_Heisenberg_coset_c='16/11',inner_rank_upper=15,
       outer_rank_upper=outer,full_rank_upper=15+outer,
       scope='All inner decorations of one E8 three-cycle; fixed-factor exchange included'))

# An anomalous X inner involution compensated by the E8 E7 A1 class.
Rbasis=[65535]+[sum(((x>>j)&1)<<x for x in range(16)) for j in range(4)]
R=span(Rbasis);C=span(nullspace(Rbasis,16))
S=sum(((((x>>0)&1)*((x>>1)&1))^(((x>>2)&1)*((x>>3)&1)))<<x for x in range(16))
assert S in C and S.bit_count()==6
short=[w for w in C if not(w&~S)]
assert short==[0,S] or set(short)=={0,S}
spin_minima=[]
for r in R:
    # Local rotated module minima: j=0,2 ->1/8, j=1 ->1/16.
    # Unrotated spin j=1 has weight3/16. Unrotated psi can only add.
    a=(r&S).bit_count();b=(r&~S).bit_count()
    minimum=F(6,8)-F(a,16)+F(3*b,16)
    spin_minima.append(dict(support=r,weight=r.bit_count(),intersection=a,minimum=str(minimum)))
    if r: assert minimum>F(3,4)
assert F(3,4)+F(1,4)==1
assert 10*3+6+133+3==172
assert 10*3+133+8+5==176
assert 10*F(3,2)+7+2+5==29
# New roots v +/- alpha/2 and +/-alpha: v^2=3/2, (alpha/2)^2=1/2.
new_roots=[(1,1),(1,-1),(-1,1),(-1,-1),(0,2),(0,-2)]
def ip(x,y):return F(3,2)*x[0]*y[0]+F(1,2)*x[1]*y[1]
assert all(ip(r,r)==2 for r in new_roots)
assert sorted(ip(new_roots[0],r) for r in new_roots)==[-2,-1,-1,1,1,2]
diagonal=[]
for u in (0,1):
    diagonal.append(dict(c=32+8*u,construction='Weight-six A1,2 inner involution on X times the type-one E8 involution',
        A1_support_mask=S,A1_support=[x for x in range(16) if S>>x&1],
        X_twisted_minimum='3/4',X_twisted_top_dimension=2,
        E8_twisted_minimum='1/4',E8_twisted_top_dimension=2,
        diagonal_type=0,diagonal_twisted_minimum='1',twisted_new_currents=4,
        V1='A1,2^10 + E7,1 + A2,1 + C^5'+(' + E8,1' if u else ''),
        V1_dimension=176+248*u,Lie_rank=24+8*u,
        affine_plus_Heisenberg_c=29+8*u,remaining_coset_c=3,
        exact_full_rank=None,rank_upper=None,rank_lower=None,
        scope='Existence and weight-one calculation; full connected quotient and full group rank remain unresolved'))

out=dict(status='PASS',budgets=budgets,
    small_factor_product_classification='C4,1^4 E8,1^m splits into the unique charge-24 C4,1^4 VOA and E8 factors; coupled upper bounds not asserted',
    z3_root_dot_histogram=dict(hist),E8_mod_three_Weyl_orbits=weyl,
    order_three_family=z3,additional_charge40_order_three_families=more_z3,
    all_E8_wreath_three_cycle_type_zero_classes=dict(c32=[[2],[8]],
        c40=[[a,b] for a,b,rho in order3_c40],all_seven_full_rank_bounds_proved=True),
    diagonal_spin_support_minima=spin_minima,diagonal_family=diagonal,
    D8_structural_reduction=dict(c=32,statement='A conformal non-simple-current extension with an unenhanced D8,1 ideal and regular mutual commutant is a diagonal involution orbifold of a charge-24 holomorphic VOA tensor E8',
        hypotheses=['strong rationality of the mutual commutant','no E8 enhancement of D8,1'],
        application='automatic finite conformal commutant for a full A1,2^16 D8,1 affine extension',
        all_Schellekens_involutions_classified=False),
    targets_1_to_4_fully_resolved=False,
    next_explicit_charge32_frontier=diagonal[0])
(ROOT/'results/round4_continuation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',small_factor_budgets=len(budgets),E8_mod_three_cosets=len(cosets),
    new_Z3_exclusions=len(z3)+len(more_z3),all_three_cycle_classes=7,new_diagonal_frontiers=len(diagonal))))
