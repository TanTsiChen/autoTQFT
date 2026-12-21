"""Independent full multiplicity-aware sparse pentagon and hexagons for D(A4).
Read only the emitted literals. One denominator per edge of a path.
"""
import measure
measure.begin()
import math
from collections import defaultdict
import json
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

data=json.loads(Path('results/D_A4.spec.json').read_bytes())
labels=data['labels']
non=labels[1:]
assert data['unit']=='1'
@lru_cache(None)
def decode(poly,index):
    # zeta6=(1+sqrt(-3))/2
    c,b,a=poly
    assert a>0 and index in (1,2)
    s=math.isqrt((4*a*c-b*b)//3)*(2*index-3)
    assert s and 3*s*s==4*a*c-b*b
    return Q(-b-s,2*a),Q(s,a)
def value(v):
    if 'rat' in v:
        return Q(*v['rat']),Q(0)
    assert v['root_order']=='real_imag_lex_exact@v1'
    return decode(tuple(v['coeffs']),v['root_index'])
def times(x,y):
    a,b=x
    c,d=y
    return a*c-b*d,(a+b)*d+b*c
def plus(x,y):
    return x[0]+y[0],x[1]+y[1]
def invert(x):
    a,b=x
    m=a*a+a*b+b*b
    return (a+b)/m,-b/m
def neg(x):
    return -x[0],-x[1]
N=defaultdict(list)
for a,b,c,n in data['N']:
    N[a,b].extend((c,i+1) for i in range(n))
R,Ri={},{}
for a,b in product(labels,repeat=2):
    for c,k in N[a,b]:
        if k>1:
            continue
        m=sum(u==c for u,i in N[a,b])
        assert m==sum(u==c for u,i in N[b,a])
        def entry(i,j):
            if '1' in (a,b):
                return Q(1),Q(0)
            return value(data['R']['|'.join((a,b,c,str(i),str(j)))])
        X=[[entry(i+1,j+1) for j in range(m)] for i in range(m)]
        if m==1:
            Y=[[invert(X[0][0])]]
        else:
            assert m==2
            (r,s),(t,u)=X
            z=invert(plus(times(r,u),neg(times(s,t))))
            Y=[[times(z,f) for f in row] for row in ((u,neg(s)),(neg(t),r))]
        for i in range(m):
            R[a,b,c,i+1]=[(j+1,x) for j,x in enumerate(X[i]) if any(x)]
            Ri[b,a,c,i+1]=[(j+1,x) for j,x in enumerate(Y[i]) if any(x)]
K=1
for v in data['F'].values():
    for x in value(v):
        K=math.lcm(K,x.denominator)
for M in R,Ri:
    for col in M.values():
        for j,v in col:
            for x in v:
                K=math.lcm(K,x.denominator)
def scale(v):
    return tuple(x.numerator*(K//x.denominator) for x in v)
F=defaultdict(list)
for key,v in data['F'].items():
    a,b,c,d,e,f,i,j,k,l=key.split('|')
    x=scale(value(v))
    if any(x):
        F[a,b,c,d,e,int(i),int(j)].append((f,int(k),int(l),x))
for M in R,Ri:
    for key,col in M.items():
        M[key]=[(j,scale(x)) for j,x in col]
for a,b,c in product(labels,repeat=3):
    if '1' not in (a,b,c):
        continue
    for e,i in N[a,b]:
        for d,j in N[e,c]:
            if a=='1': f,k,l=d,j,1
            elif b=='1': f,k,l=c,1,j
            else: f,k,l=b,1,i
            F[a,b,c,d,e,i,j]=[(f,k,l,(K,0))]
def acc(T,key,w):
    v=plus(T.get(key,(0,0)),w)
    if any(v):
        T[key]=v
    else:
        T.pop(key,None)
print('denominator',K,flush=True)
for M in R,Ri:
    cnt=0
    for c,a,b in product(non,repeat=3):
        for e,i in N[c,a]:
            for d,j in N[e,b]:
                s={}; t={}
                for i2,x in M[c,a,e,i]:
                    for g,k,l,y in F[a,c,b,d,e,i2,j]:
                        for r,z in M[c,b,g,k]:
                            acc(s,(g,r,l),times(times(x,y),z))
                for f,p,q,x in F[c,a,b,d,e,i,j]:
                    for r,y in M[c,f,d,q]:
                        for g,k,l,z in F[a,b,c,d,f,p,r]:
                            acc(t,(g,k,l),times(times(x,y),z))
                assert s and s==t,(c,a,b,e,d,i,j,s,t)
                cnt+=1
    print('hexagon rows',('positive' if M is R else 'negative'),cnt,flush=True)
cnt=0
for a,b,c,d in product(non,repeat=4):
    for u,i in N[a,b]:
        for v,j in N[u,c]:
            for e,k in N[v,d]:
                S={}; T={}
                for w,l,m,x in F[u,c,d,e,v,j,k]:
                    for t,p,q,y in F[a,b,w,e,u,i,m]:
                        z0,z1=times(x,y)
                        acc(S,(w,t,l,p,q),(z0*K,z1*K))
                for h,l,m,x in F[a,b,c,v,u,i,j]:
                    for t,p,q,y in F[a,h,d,e,v,m,k]:
                        xy=times(x,y)
                        for w,r,s,z in F[b,c,d,t,h,l,p]:
                            acc(T,(w,t,r,s,q),times(xy,z))
                assert S and S==T,(a,b,c,d,e,u,v,i,j,k,S,T)
                cnt+=1
print('pentagon rows',cnt,'all exact, strict unit equations by normalization',flush=True)
