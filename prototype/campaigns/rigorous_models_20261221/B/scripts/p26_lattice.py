"""Independent check of the data algebra, torus witness and spoke change.
All contractions are over Z/4, signs, or exact polynomials. No diagonalization.
"""
import limits
from itertools import product
from collections import Counter
from sympy import Matrix, eye, sqrt, symbols, expand, simplify

S=(1,-1)
def frame(a,b,c):return a,1,-c,-a*b
def gauge(s,j):
    return [x*(-1 if j in ends else 1) for x,ends in zip(s,[(0,1),(0,3),(1,2),(2,3)])]
for s in product(S,repeat=4):
    for j in range(4):
        t=frame(*gauge(s,j)[:3])
        assert tuple(q*(-1 if k==j else 1) for k,q in enumerate(t))==tuple(
            p*(-1 if j==1 else 1) for p in frame(*s[:3]))
        assert gauge(gauge(s,j),j)==list(s)
# Words on a pair of squares including the torus seams.
corners=[(0,0),(1,0),(1,1),(0,1)]
def add(p,q,L):return tuple((i+j)%n for i,j,n in zip(p,q,L))
def signs(p,L):
    u=[add(p,d,L) for d in corners]
    return [(u[0],0),(u[0],1),(u[1],1),(u[3],0)]
def word(p,L,env,rot=False):
    a,b,c,d=[env[t] for t in signs(p,L)]
    ans={}
    for j,dxy in enumerate(corners):
        u=add(p,dxy,L)
        n=frame(a,b,c)[j]
        X,Z=(n,0) if j%2 else (0,n)
        ans[u]=(-Z,X) if rot and sum(u)%2 else (X,Z)
    return ans
def comm(x,y):
    return sum(x[v][1]*y[v][0]-x[v][0]*y[v][1] for v in x.keys()&y.keys())%4
L=(6,8);p=(5,7)
for dv in [(0,1),(1,0),(1,1),(1,-1)]:
    q=add(p,dv,L)
    ix=set(signs(p,L)+signs(q,L))
    counts=Counter()
    for z in product(S,repeat=len(ix)):
        env=dict(zip(ix,z))
        u,v=word(p,L,env),word(q,L,env)
        a,b,c,d=[env[e] for e in signs(p,L)]
        k=comm(u,v)
        assert k==((a*b*d-c)%4 if dv==(0,1) else 0)
        assert k==comm(word(p,L,env,True),word(q,L,env,True))
        counts[k]+=1
    print('seam shift',dv,'commutator phase exponents',counts)
# On the active lines C^2=1, the shared check has word B,
# and either A=C or A=-C (AC central). Direct identities suffice.
A=Matrix.diag(1,-1)
B=Matrix([[0,1],[1,0]])
assert A*B+B*A==Matrix.zeros(2)
assert (A+B)**2==2*eye(2)
assert (2*A+B)**2==5*eye(2)
v=Matrix([2+sqrt(5),1])
assert ((2*A+B)*v-sqrt(5)*v).applyfunc(simplify)==Matrix.zeros(2,1)
print('two and three local losses',4-2*sqrt(2),6-2*sqrt(5))
for L in [(6,6),(6,8),(10,6)]:
    sites=list(product(*map(range,L)))
    mid=(0,L[1]-1)
    env={(p,i):1 for p in sites for i in range(2)}
    env[mid,0]=-1
    neg=[p for p in sites if sum(env[e]<0 for e in signs(p,L))%2]
    assert set(neg)=={mid,add(mid,(0,-1),L)}
    W={p:word(p,L,env,True) for p in sites}
    for p in sites:
        assert all(pair[sum(p)%2]==0 for pair in W[p].values())
    assert {(p,q) for p,q in product(sites,repeat=2) if comm(W[p],W[q])}=={
        (i,j) for p in neg for q in [add(p,(0,1),L)] for i,j in [(p,q),(q,p)]}
    # Determine the unsigned rotated incidence convention on the periodic graph.
    inc={u:[] for u in sites}
    for p in sites:
        if sum(p)%2:
            for j,dxy in enumerate(corners):inc[add(p,dxy,L)].append((-1,1,1,-1)[j])
    assert all(sorted(x)==[-1,1] for x in inc.values())
    print('two adjacent defects straddling seam',L,'middle',mid,'negative faces',neg)
# Spokes (ordered around odd square), including the ancilla choice and
# retention of the (possibly wrong) product.
def spokes(s,anchor):
    a,b,c,d=s
    return (anchor,anchor*a,anchor*a*c,anchor*a*c*d),a*b*c*d
states=set()
for s in product(S,repeat=4):
    for anchor in S:
        ell,Bp=spokes(s,anchor)
        states.add((ell,Bp))
        assert spokes(s,-anchor)[0]==tuple(-j for j in ell)
        for j in range(4):
            other,b1=spokes(gauge(s,j),anchor)
            assert Bp==b1
            assert other==tuple(q*(-1 if k==j else 1)*(-1 if j==0 else 1) for k,q in enumerate(ell))
        if Bp==1:
            a,b,c,d=s
            assert ell==tuple(ell[1]*x for x in (a,1,c,a*b))
assert len(states)==32

def mul(x,y):return ((x[0]+x[1]*y[0])%4,x[1]*y[1])
def inverse(x):return ((-x[0]*x[1])%4,x[1])
def letter(u,l,r):return ((l*u)%4,l*r)
space=set()
for u,l,r in product(range(4),S,S):
    g=letter(u,l,r)
    space.add((g,l))
    assert letter(-u,-l,-r)==g
    assert letter(u,-l,r)==mul((0,-1),g)
    assert letter(u,l,-r)==mul(g,(0,-1))
    assert letter(u+l,l,r)==mul((1,1),g)
    assert letter(u-r,l,r)==mul(g,(3,1))
assert len(space)==16
print('binary change 32 words, link bijection 16 words with both left and right actions')
hol=Counter()
for edges in product(list(product(S,repeat=2)),repeat=4):
    # Order by traversal. Last two regular links reverse orientation.
    (l0,r0),(l1,r1),(l2,r2),(l3,r3)=edges
    a,c,d,b=r0*l1,r1*r2,l2*r3,l3*l0
    for u in product(range(4),repeat=4):
        h=(0,1)
        for j,(l,r) in enumerate(edges):
            w=letter(u[j],l,r)
            h=mul(h,w if j<2 else inverse(w))
        assert h[1]==a*b*c*d
        assert h[0]==l0*(u[0]+a*u[1]-a*c*u[2]-a*c*d*u[3])%4
        if h[1]==1:
            assert h[0]==l0*a*sum(x*y for x,y in zip(frame(a,b,c),u))%4
        hol[h]+=1
assert len(hol)==8 and set(hol.values())=={8192}
print('oriented face',sum(hol.values()),hol)
print('PASS local algebra, shared-flux witness, seam orientations and ordinary group map')
