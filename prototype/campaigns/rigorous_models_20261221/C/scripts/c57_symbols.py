"""Unitary splitting bases for GLM on 4Z, and the full rank-15 presentation."""
import budget
from itertools import product
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from pathlib import Path
import json
# 0..15 = untwisted lines. 16,17 = reflection objects.
def g(a): return (-a)%16 if a<16 else a
def om(a,b,c): return (-1)**(a*((b+c)//16))
def tau(a,b,t):
    if a<16 and b<16: return om(a,b,g(b))
    if a<16: return om(a+b,a,g(a))
    if b<16: return om(a,b,g(b))
    return om(a,t,g(t))
def mul(a,b):
    if a<16 and b<16: return [(a+b)%16]
    if a>=16 and b>=16: return range((a+b)%2,16,2)
    return [16+(a+b)%2]
# Values are zeta_64^j / (sqrt(2))^h. 32 added to j encodes a minus.
def sgn(x): return 32*(x<0)
def assoc(a,b,c,d,e,f):
    if a<16:
        if b<16:
            return (sgn(om(a,b,c) if c<16 else om(a+b+c,a,b)),0)
        if c<16: return (2*a*c,0)
        return (sgn(om(a+b,a,f)),0)
    if b<16:
        if c<16: return (sgn(om(a,b,c)),0)
        return (2*b*d,0)
    if c<16: return (sgn(om(a,e,c)),0)
    return (-2*e*f,3)
def cross(a,b,t):
    if a<16:
        if b<16: return 2*a*b
        return -a*a
    if b<16: return -b*b+sgn(om(a+b,b,g(b)))
    return t*t-4
# Underlying objects and the scalar part of their equivariant maps
U={'I':(0,), 'J':(0,), 'K':(8,), 'L':(8,)}
U.update({'Y'+str(j):(j,16-j) for j in range(1,8)})
U.update({'D':(16,), 'E':(16,), 'P':(17,), 'Q':(17,)})
h={a:-1 if a in 'JLEQ' else 1 for a in U}
V={}; N={}; dim={'I':1,'J':1,'K':1,'L':1}
for A,B in product(U,repeat=2):
    N[A,B]=[]
    for C in U:
        # Equivariance orbits of elementary inclusions C_t --> A_a B_b
        legs=[(a,b,t) for a,b,t in product(U[A],U[B],U[C]) if t in mul(a,b)]
        for u in legs:
            v=tuple(map(g,u))
            if v<u: continue
            a,b,t=u
            p=h[A]*h[B]*h[C]*tau(a,b,t)
            assert p==h[A]*h[B]*h[C]*tau(*v)
            if u==v and p==-1: continue
            assert (A,B,C) not in V
            norm=int(u!=v and g(t)==t)
            V[A,B,C]={u:(0,norm),v:(sgn(p),norm)}
            N[A,B].append(C)
assert all(N.values())
@lru_cache(None)
def literal(terms):
    # Reduce in ascending powers modulo t^32+1. sqrt(2)=t^8+t^-8.
    v=[Fraction(0)]*32
    for j,k in terms:
        for l in (j-8,j+8) if k%2 else (j,):
            v[l%32]+=Fraction((-1)**((l//32)%2),2**((k+1)//2))
    while len(v)>1 and not v[-1]: v.pop()
    y=[[x.numerator,x.denominator] for x in v]
    return {'rat':y[0]} if len(y)==1 else {'coordinates':y}
def f(A,B,C,D,E,F):
    answers=[]
    for d in U[D]:
        z=[]
        for (e,c,r),(p,i) in V[E,C,D].items():
            if r!=d: continue
            for (a,b,s),(q,j) in V[A,B,E].items():
                if s!=e: continue
                for (aa,f,t),(m,k) in V[A,F,D].items():
                    if aa!=a or t!=d or (b,c,f) not in V[B,C,F]: continue
                    n,l=V[B,C,F][b,c,f]
                    x,y=assoc(a,b,c,d,e,f)
                    z.append(((x+p+q-m-n)%64,y+i+j+k+l))
        answers.append(literal(tuple(z)))
    assert answers.count(answers[0])==len(answers)
    return answers[0]
def r(A,B,C):
    answers=[]
    for t in U[C]:
        z=[]
        for (a,b,v),(p,i) in V[A,B,C].items():
            if v!=t:continue
            u=b if a<16 else g(b)
            q,j=V[B,A,C][u,a,t]
            z.append(((p+cross(a,b,t)+(sgn(h[B]) if a>=16 else 0)-q)%64,i+j))
        answers.append(literal(tuple(z)))
    assert answers.count(answers[0])==len(answers)
    return answers[0]
F={};R={}
for a,b in product(U,repeat=2):
    if 'I' in (a,b):continue
    for e in N[a,b]:
        R['|'.join((a,b,e))]=r(a,b,e)
        for c in U:
            if c=='I': continue
            for d,t in product(N[e,c],N[b,c]):
                if d in N[a,t]:
                    key=(a,b,c,d,e,t)
                    F['|'.join(key)]=f(*key)
data=dict(schema='spec@v3',cat='C57 positive chirality',indexing='scalar@v1',
          multiplicity_free=True,labels=list(U),unit='I',
          coefficient_field=dict(coeffs=[1]+[0]*31+[1],root_order='real_imag_lex_exact@v1',root_index=32),
          N=[[a,b,c,1] for a,b in N for c in N[a,b]],F=F,R=R)
out=Path('results/r4/c57_nfr.json')
out.write_text(json.dumps(data,separators=(',',':'))+'\n')
print('labels',U,'sign',h)
print('N F R',len(V),len(F),len(R),'including explicit F zeroes',sum(x=={'rat':[0,1]} for x in F.values()))
print('distinct F and R',len(set(map(str,F.values()))),len(set(map(str,R.values()))))
print(out,out.stat().st_size,'bytes')
print('D D, D P, Y1 D',N['D','D'],N['D','P'],N['Y1','D'])
