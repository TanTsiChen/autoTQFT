"""Finite checks for the two local reductions, swap coefficient, exchange of CAR
columns, charge signs and flat ranks. No solver for the many-body spectrum."""
import measure
measure.begin()
from itertools import product
from collections import Counter
from math import prod
from fractions import Fraction as F
import sympy as s
I=s.eye(2)
X=s.Matrix([[0,1],[1,0]])
Z=s.diag(1,-1)
Y=s.I*X*Z
k=s.kronecker_product
sw=s.zeros(16)
for a,b in product(range(4),repeat=2):sw[a*4+b,b*4+a]=1
G=[k(X,I),k(Y,I),k(Z,X),k(Z,Y)]
pauli=[k(u,v) for u,v in product([I,X,Y,Z],repeat=2)]
assert sum((k(m,m) for m in pauli),s.zeros(16))==4*sw
corners=[G[j]*G[l] for j,l in ((0,2),(2,1),(1,3),(3,0))]
flips=[sum(a*b!=b*a for b in corners) for a in pauli]
assert Counter(flips)=={0:2,2:12,4:2}
assert [p for p,n in zip(pauli,flips) if not n]==[s.eye(4),k(Z,Z)]
q=s.Symbol('q',real=True)
rho=(s.eye(4)+q*k(Z,Z))/4
assert s.expand((k(rho,rho)*sw).trace())==(1+q**2)/4
print('swap compression, face changes',sorted(Counter(flips).items()),'c_L=(1+q^2)/4')

# D4 written as a permutation bit and two signs, acting on the left.
D=list(product(range(2),(-1,1),(-1,1)))
unit=(0,1,1)
def mul(g,h):
    t,a,b=g
    k,c,d=h
    if t:c,d=d,c
    return t^k,a*c,b*d
inv={g:next(h for h in D if mul(g,h)==unit) for g in D}
def diff(x,y):return mul(x,inv[y])
def apply(g,v):
    t,a,b=g
    return a*v[t],b*v[1-t]
def det(g):return (-1)**g[0]*g[1]*g[2]
def orbit(g,h):
    return min((diff(mul(a,g),a),diff(mul(a,h),a)) for a in D)
nonzero=[v for v in product([-1,0,1],repeat=2) if v!=(0,0)]
def passes(g,h):return not any(apply(g,v)==apply(h,v)==v for v in nonzero)
commuting=[(g,h) for g,h in product(D,repeat=2) if mul(g,h)==mul(h,g)]
flat={orbit(g,h) for g,h in commuting if passes(g,h)}
p=Counter((g[0],h[0]) for g,h in flat)
d=Counter((det(g),det(h)) for g,h in flat)
assert p=={(0,0):6,(0,1):3,(1,0):3,(1,1):3} and sorted(d.values())==[2,2,2,9]
print('trivial and nontrivial permutation bundles',sorted(p.items()),'determinants',sorted(d.items()))
# Check local frame moves on a 2x2 interior with a fixed exterior collar.
box=list(product(range(4),repeat=2))
inside=list(product((1,2),repeat=2))
edge=[(v,w) for v,w in product(box,repeat=2)
      if (w[0]-v[0],w[1]-v[1]) in ((1,0),(0,1))]
plaquettes=[]
for i,j in product(range(3),repeat=2):
    a,b,c,d=(i,j),(i+1,j),(i+1,j+1),(i,j+1)
    plaquettes.append(((a,b),(b,c),(d,c),(a,d)))
seen=set()
for f in product(D,repeat=4):
    g=dict.fromkeys(box,unit)
    g.update(zip(inside,f))
    conn={(v,w):diff(g[v],g[w]) for v,w in edge}
    assert all(mul(conn[a],conn[b])==mul(conn[d],conn[c]) for a,b,c,d in plaquettes)
    restored={v:unit for v in box if v not in inside}
    for i,j in inside:restored[i,j]=mul(inv[conn[(i-1,j),(i,j)]],restored[i-1,j])
    assert restored==g
    seen.add(tuple(conn.values()))
assert len(seen)==8**4
print(len(seen),'flat disks, relative transformation reconstructed uniquely at fixed exterior')
# Frame isometry on one interior vertex with its two matter quartets.
# Use the binary coordinate of its star orbit.
# For both characters, the compression of B is eta times the actual swap.
for sign in (1,-1):
    V=s.eye(16).col_join(sign*sw)
    B=k(X,s.eye(16))
    Gv=k(X,sw)
    assert V.H*V==2*s.eye(16) and Gv*V==sign*V
    assert V.H*B*V==2*sign*sw
    assert s.expand((k(rho,rho)*V.H*B*V).trace()/2)==sign*(1+q**2)/4
print('both local charge embeddings, bare flip -> signed full swap')
# Check the Gaussian exchange generator on a complex non-coordinate plane.
J=(3*k(I,X*Z)+4*k(X*Z,Z))/5
assert J.T==-J and J*J==-s.eye(4)
P=(s.eye(4)+s.I*J)/2
assert P.H==P and P*P==P and P+P.conjugate()==s.eye(4)
gam=[]
for i in range(4):
    for a in (X,Y):gam.append(k(*([Z]*i+[a]+[I]*(3-i))))
c,d=gam[:4],gam[4:]
for bits in product(range(2),repeat=4):
    mask=s.diag(*bits)
    R=P*mask*P+P.conjugate()*mask*P.conjugate()
    assert R.T==R and R==R.conjugate() and R*J==J*R
    U=sum((R[i,j]*c[i]*d[j] for i,j in product(range(4),repeat=2)),s.zeros(16))/2
    V=s.zeros(16)
    for j,b in enumerate(bits):
        if not b:continue
        a,h=(sum((P[j,l]*w[l] for l in range(4)),s.zeros(16)) for w in [c,d])
        V+=(a.H*h-h.H*a)/2
    assert U==V and U.H==-U
    for j in range(4):
        assert c[j]*U-U*c[j]==sum((R[j,l]*d[l] for l in range(4)),s.zeros(16))
print('16 coordinate masks, two-copy CAR generator and commutator identities')
# Bound the s-dependent charge coefficient after the leading flow.
r,l,t=s.symbols('r l t')
coef=2*(1-r+r**2*l*(1+t*q**2)/4)
assert s.expand(coef-l/2-((1-r)*(2-(1+r)*l/2)+r*r*l*t*q*q/2))==0
assert F(1,2)-F(1,8)-F(1,8)>F(1,8)
assert 120-2-2*48>3
print('uniform coefficient identity for r=s^2,l=lambda^2, path fraction t; leakage exponent',120-2-2*48)
