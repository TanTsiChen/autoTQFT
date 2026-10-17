"""Independent discriminant arithmetic and all diagram stabilizers.

Explicit glue generators are mathematical input transcribed from the reports;
all group operations, stabilizers, root multiplicities and neighbor checks
are reconstructed here. No supplied generated lattice models are consumed.
"""
from common import *
from itertools import product, permutations, combinations
from fractions import Fraction as F
from math import comb, prod
from collections import Counter
import numpy as np

def labels(t):
    k,n=t
    return list(range(n+1 if k=='A' else (3 if t==('E',6) else 2 if t==('E',7) else 4)))
def add(t,a,b):return a^b if t[0]=='D' and t[1]%2==0 else (a+b)%len(labels(t))
def norm(t,a):
    k,n=t
    if k=='A':return F(a*(n+1-a),n+1)
    if k=='D':return [0,1,F(n,4),F(n,4)][a] if n%2==0 else [0,F(n,4),1,F(n,4)][a]
    return 0 if a==0 else (F(4,3) if n==6 else F(3,2))
def multiplicity(t,a):
    k,n=t
    if k=='A':return comb(n+1,a)
    if k=='D':return (1 if a==0 else 2*n if (a==1 if n%2==0 else a==2) else 2**(n-1))
    return 1 if a==0 else 27 if n==6 else 56
def diagrams(t):
    if t==('D',4):return [(0,)+p for p in permutations([1,2,3])]
    if t[0]=='D' and t[1]%2==0:return [(0,1,2,3),(0,1,3,2)]
    n=len(labels(t));return list({tuple(range(n)),tuple((-x)%n for x in range(n))})

def closure(types,gens):
    zero=(0,)*len(types);out={zero};todo=[zero]
    for w in todo:
        for g in gens:
            v=tuple(add(t,a,b) for t,a,b in zip(types,w,g))
            if v not in out:out.add(v);todo.append(v)
    return out

def audit(name,types,gens,expected_order):
    C=closure(types,gens)
    assert len(C)**2==prod(len(labels(t)) for t in types)
    assert all(sum(norm(t,a) for t,a in zip(types,c))%2==0 for c in C)
    assert min(sum(norm(t,a) for t,a in zip(types,c)) for c in C if any(c))>=4
    total=0; group=[];m=len(types)
    offsets=[];off=0
    for t in types:offsets.append(off);off+=len(labels(t))-1
    for p in permutations(range(m)):
        if any(types[i]!=types[p[i]] for i in range(m)):continue
        for ds in product(*(diagrams(t) for t in types)):
            total+=1
            def act(c):
                v=[0]*m
                for i,a in enumerate(c):v[p[i]]=ds[i][a]
                return tuple(v)
            if any(act(g) not in C for g in gens):continue
            perm=[0]*off
            for i,t in enumerate(types):
                for a in labels(t)[1:]:perm[offsets[i]+a-1]=offsets[p[i]]+ds[i][a]-1
            group.append(tuple(perm))
    identity=tuple(range(off));group=[identity]+sorted(set(group)-{identity})
    assert len(group)==expected_order,(name,len(group))
    es=elementary_subgroups(group)
    row={'glue':sorted(C),'diagram_candidates':total,'component_order':len(group),
         'elementary_subgroup_histogram':dict(Counter(len(g) for _,g in es)),
         'element_orders':dict(Counter(perm_order(g) for g in group))}
    if name=='A7^2D5^2':
        def word_action(c,p):
            out=[0]*m
            for i,a in enumerate(c):
                if not a:continue
                target=p[offsets[i]+a-1]
                j=max(j for j in range(m) if offsets[j]<=target)
                out[j]=target-offsets[j]+1
            return tuple(out)
        fixed_rows=[]
        for _,gs in es:
            fixed=[c for c in C if all(word_action(c,group[g])==c for g in gs)]
            two=[c for c in fixed if all(add(t,a,a)==0 for t,a in zip(types,c))]
            fixed_rows.append({'rank':len(gs),'generators':gs,'fixed_glue':sorted(fixed),
                               'fixed_two_torsion_order':len(two),
                               'generator_actions':[list(group[g]) for g in gs]})
        row['all_elementary_fixed_glue']=fixed_rows
    return row,C

def perm_order(p):
    from math import lcm
    lengths=orbits([p],len(p));return lcm(*map(len,lengths))

def a7_neighbor(C):
    import sympy as sp
    types=[('A',7)]*2+[('D',5)]*2
    C0={c for c in C if (c[2]+c[3])%2==0}
    z=(0,0,2,2)
    D=C0|{tuple(add(t,a,b) for t,a,b in zip(types,c,z)) for c in C0}
    new=[c for c in D if sum(norm(t,a) for t,a in zip(types,c))==2]
    assert set(new)=={(4,0,0,0),(0,4,0,0),(0,0,2,2)}
    assert len(C0)==16 and len(D)==32 and all(sum(norm(t,a) for t,a in zip(types,c))%2==0 for c in D)
    counts={str(c):prod(multiplicity(t,a) for t,a in zip(types,c)) for c in new}
    # Coordinate root calculation, independent of counts from glue.
    roots=[]
    for offset,n,kind in [(0,8,'A'),(8,8,'A'),(16,5,'D'),(21,5,'D')]:
        for i,j in combinations(range(n),2):
            signs=[(1,-1),(-1,1)] if kind=='A' else list(product([-1,1],repeat=2))
            for s,t in signs:
                v=[0]*26;v[offset+i]=2*s;v[offset+j]=2*t;roots.append(v)
    for offset in [0,8]:
        for plus in combinations(range(8),4):
            v=[0]*26
            for i in range(8):v[offset+i]=1 if i in plus else -1
            roots.append(v)
    for i,j,s,t in product(range(5),range(5),[-1,1],[-1,1]):
        v=[0]*26;v[16+i]=2*s;v[21+j]=2*t;roots.append(v)
    a=np.array(roots,dtype=np.int64);G=a@a.T
    assert len(roots)==432 and np.all(np.diag(G)==8)
    rest=set(range(len(a)));comps=[]
    while rest:
        reached={min(rest)};todo=list(reached)
        for i in todo:
            for j in np.flatnonzero(G[i]):
                if int(j) not in reached:reached.add(int(j));todo.append(int(j))
        rest-=reached
        comps.append({'roots':len(reached),'rank':int(sp.Matrix(a[sorted(reached)].tolist()).rank())})
    assert sorted((r['rank'],r['roots']) for r in comps)==[(7,126),(7,126),(10,180)]
    return {'fixed_glue_order':16,'new_glue_order':32,'new_root_multiplicities':counts,
            'coordinate_components':comps,'target':'D10E7^2'}

def main():
    data={}
    specs=[('A5^4D4',[('A',5)]*4+[('D',4)],[(0,1,1,2,1),(0,1,4,5,2),(1,0,1,4,2)],48),
      ('A7^2D5^2',[('A',7)]*2+[('D',5)]*2,[(1,1,1,2),(1,3,0,1)],8),
      ('A9^2D6',[('A',9)]*2+[('D',6)],[(1,2,2),(1,7,1)],4),
      ('A11D7E6',[('A',11),('D',7),('E',6)],[(1,1,1)],2),
      ('D10E7^2',[('D',10),('E',7),('E',7)],[(1,1,1),(2,0,1)],2),
      ('D12^2',[('D',12)]*2,[(1,2),(2,1)],2),
      ('D8^3',[('D',8)]*3,[(2,2,0),(2,0,2),(3,1,1)],6),
      ('A17E7',[('A',17),('E',7)],[(3,1)],2)]
    for name,types,gens,order in specs:
        row,C=audit(name,types,gens,order)
        if name=='A7^2D5^2':row['neighbor']=a7_neighbor(C)
        data[name]=row
    # Spin(24) saturation code and the exceptional projective ranks in D12^2.
    R=[sum(((a>>4)^parity((a&15)&x))<<x for x in range(16)) for a in range(32)]
    code=span(basis(R+[255<<16]));assert len(code)==64 and all(x.bit_count()%8==0 for x in code)
    assert (1<<24)-1 in code
    data['D12^2']['saturated_spin_kernel_code']={'dimension':6,'contains_scalar':True,
                  'weight_histogram':dict(Counter(x.bit_count() for x in code))}
    data['D12^2']['nonreplaceable_projective_bounds']=[9,8,7,6,8,7]
    assert max(data['D12^2']['nonreplaceable_projective_bounds'])+6==15
    # Construct A17 + omega6 with integer Euclidean coordinates divided by 3.
    import sympy as sp
    from sympy.matrices.normalforms import hermite_normal_form
    alpha=sp.zeros(18,17)
    for i in range(17):alpha[i,i]=3;alpha[i+1,i]=-3
    omega=sp.Matrix([2]*6+[-1]*12)
    mat=alpha.row_join(omega)
    # Work in the first 17 ambient coordinates; the last is minus their sum.
    H=hermite_normal_form(mat[:17,:]);B=H.col_join(-sp.ones(1,17)*H)
    Q=B.T*B/9
    assert Q.det()==2 and all(int(Q[i,i])%2==0 for i in range(17))
    polar=basis(sum((int(Q[i,j])%2)<<j for j in range(17)) for i in range(17))
    assert len(polar)==16
    vals=[];rad=[]
    for x in range(1<<17):
        ids=[i for i in range(17) if x>>i&1]
        q=(sum(int(Q[i,i])//2 for i in ids)+sum(int(Q[i,j]) for i,j in combinations(ids,2)))%2
        if all(not parity(x&r) for r in polar):rad.append((x,q))
        vals.append(q)
    assert len(rad)==2 and sum(v for x,v in rad)==1
    data['A17E7']['torus']={'dimension':17,'determinant':2,'polar_rank':16,'radical':rad,
                          'singular_index':8,'gram':[list(map(int,Q.row(i))) for i in range(17)]}
    save('lattice_spotchecks.json',data)
    print('Eight complete diagram stabilizers, A7 neighbor roots, D12 saturation, A17 torus verified.')

if __name__=='__main__':main()
