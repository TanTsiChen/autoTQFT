"""Realized fusion-level counterexample, NOT a modular condensation.

M=TY(Z9,chi,+1/3) x Vec_Z15. The involution sends (a,h) to
(-a,-h) and (m,h) to (m,-h). The standard TY associators are invariant
under simultaneous inversion; this gives a strict order-two tensor action.
C=M^Z2, A=Fun(Z2), and C_A=M. The designated child D=Vec_(Z9xZ15)
is the neutral component of M, not a claimed local modular category.

We independently build the full equivariantization based ring and verify
all associativity equations, duality, dimensions, and the restriction ring
homomorphism. The F-symbol existence is by the standard TY construction.
"""
from itertools import product
from collections import Counter
from pathlib import Path
import json
from spectra import Cyclo,spectrum,record

G,H=9,15
labels=[(a,h) for a in range(G+1) for h in range(H)] # a=G denotes m
idx={x:i for i,x in enumerate(labels)}
def inv_label(x):
    a,h=x;return (G if a==G else (-a)%G,(-h)%H)
def mtimes(x,y):
    a,h=x;b,k=y;t=(h+k)%H
    if a==G and b==G:return [(c,t) for c in range(G)]
    if a==G or b==G:return [(G,t)]
    return [((a+b)%G,t)]
def mdim(x):return 3 if x[0]==G else 1
seen=set();simples=[]
for x in labels:
    if x in seen:continue
    orb=tuple(sorted({x,inv_label(x)}));seen.update(orb)
    if len(orb)==1:
        for sign in [1,-1]:simples.append((orb,sign))
    else:simples.append((orb,0))
r=len(simples);assert r==78
lookup={entry:i for i,entry in enumerate(simples)}
N={};B=[]
for orb,sign in simples:B.append([int(x in orb) for x in labels])
for i,(oi,si) in enumerate(simples):
    for j,(oj,sj) in enumerate(simples):
        channels=Counter();fixed_channels=Counter()
        eps=(si or 1)*(sj or 1)
        for x,y in product(oi,oj):
            for z in mtimes(x,y):
                channels[z]+=1
                if x==inv_label(x) and y==inv_label(y) and z==inv_label(z):fixed_channels[z]+=eps
        out={}
        for k,(ok,sk) in enumerate(simples):
            z=ok[0]
            if sk:
                value=channels[z]+sk*fixed_channels[z]
                assert value%2==0;value//=2
            else:value=channels[z]
            assert value>=0
            if value:out[k]=value
        N[i,j]=out
        actual=Counter()
        for k,n in out.items():
            for z in simples[k][0]:actual[z]+=n
        assert actual==channels,'Restriction must preserve multiplication'
unit=lookup[(((0,0),),1)];dims=[sum(mdim(x) for x in orb) for orb,s in simples]
assert Counter(dims)=={1:2,2:67,3:2,6:7}
for i in range(r):
    assert N[unit,i]=={i:1}
    duals=[j for j in range(r) if N[i,j].get(unit)]
    assert len(duals)==1 and N[i,duals[0]][unit]==1
    for j in range(r):
        assert sum(dims[k]*n for k,n in N[i,j].items())==dims[i]*dims[j]
        assert N[i,j]==N[j,i]
checks=0
for i,j,k in product(range(r),repeat=3):
    left=Counter();right=Counter()
    for m,n in N[i,j].items():
        for l,v in N[m,k].items():left[l]+=n*v
    for m,n in N[j,k].items():
        for l,v in N[i,m].items():right[l]+=n*v
    assert left==right,(i,j,k)
    checks+=1
Mdim=[mdim(x) for x in labels]
assert all(sum(b*v for b,v in zip(row,Mdim))==d for row,d in zip(B,dims))
assert all(sum(B[i][j]*dims[i] for i in range(r))==2*Mdim[j] for j in range(len(labels)))
F=Cyclo(4);c=F.K.convert
rec=record('TY_Z9_x_Vec_Z15_inversion_equivariantization','REALIZED FUSION ANALOGUE; not modular',
           spectrum(F,[c(d*d) for d in dims]),spectrum(F,[c(1)]*135),F,
           evidence='Standard unitary TY category and strict tensor action; based ring fully reconstructed and associativity checked.',
           parent_dimensions=dims,module_dimensions=Mdim,algebra_dimension=2,
           parent_global_dimension=540,module_global_dimension=270,designated_child_global_dimension=135,
           actual_module_category='TY(Z9) x Vec_Z15',designated_child='Vec_(Z9 x Z15), neutral fusion subcategory',
           restriction=B,associativity_triples=checks,
           caveat='No braiding compatible with this being the stated modular condensation is asserted; this is NOT an A13 counterexample.')
assert rec['cross_g1_to_g3'][0]=='-24300'
assert rec['certificate']['status']=='FAIL'
Path('results/fusion_analogue.json').write_text(json.dumps(rec,indent=2)+'\n')
Path('results/fusion_analogue_ring.json').write_text(json.dumps(dict(
    module_labels=labels,equivariant_labels=simples,unit=unit,
    products=[dict(i=i,j=j,terms=[[k,n] for k,n in terms.items()]) for (i,j),terms in N.items()]),separators=(',',':'))+'\n')
print('rank',r,'associativity triples',checks,'Z1,Z2',rec['Z_parent'][:2],'cross',rec['cross_g1_to_g3'][0])
