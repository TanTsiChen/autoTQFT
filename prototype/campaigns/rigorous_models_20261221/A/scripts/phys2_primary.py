"""Independent finite-order Bloch recursion and Hu-Kane Lie-algebra test. No spectra."""
import measure
measure.begin()
import sympy as s
from itertools import combinations,product
from collections import defaultdict, Counter
from fractions import Fraction as F
from math import comb

# Work in the free word algebra with ab=ba, each letter Hermitian.
# B denotes the whole compass Hamiltonian, counted at order 2.
def norm(w):
    return 'B'.join(''.join(sorted(z)) for z in w.split('B'))
def add(*ps):
    a=defaultdict(F)
    for p in ps:
        for w,x in p.items():a[norm(w)]+=x
    return {w:x for w,x in sorted(a.items()) if x}
def prod(p,q,c=F(1)):
    return add(*({u+v:c*x*y} for u,x in p.items() for v,y in q.items()))
def comm(p,q):return add(prod(p,q),prod(q,p,-1))
def show(p):return ' '.join(str(x)+'*'+w for w,x in p.items())
I={'':F(1)}
B={'B':F(1)}
for n in [1,2,3]:
    S=[{chr(97+i):F(1)} for i in range(n)]
    wave=[{0:I}]
    H=[{}]
    for k in range(1,5):
        v={}
        for t in range(2**n):
            v[t]=add(*(prod(ss,wave[k-1].get(t^(1<<i),{})) for i,ss in enumerate(S)),
                     prod(B,wave[k-2].get(t,{})) if k>=2 else {})
        H.append(v[0])
        wave.append({t:prod(I,add(v[t],*(prod(wave[k-l].get(t,{}),H[l],-1)
                       for l in range(1,k))),F(-1,2*t.bit_count())) for t in v if t})
    metric2=add(*(prod({w[::-1]:x for w,x in a.items()},a) for a in wave[1].values()))
    canon=add(H[4],prod(I,comm(metric2,H[2]),F(1,2)))
    assert not H[1] and not H[3]
    assert H[2]==add(B,*(prod(x,x,F(-1,2)) for x in S))
    assert canon==add(*(prod(prod(x,x),prod(x,x),F(1,8)) for x in S),
                       *(prod(I,comm(x,comm(x,B)),F(-1,8)) for x in S))
    print('centres',n,'H2',show(H[2]),'H4',show(canon))
for n in range(2,8):
    for m in (2,4):
        counts=Counter()
        for j in product(range(n),repeat=m):
            mask=0
            for k in j:mask ^= 1<<k
            counts[mask]+=1
        coeff=({0:n,2:2} if m==2 else {0:3*n*n-2*n,2:12*n-16,4:24})
        assert all(counts[x]==coeff.get(x.bit_count(),0) for x in range(1<<n))
    print(n,'spokes S4 scalar/pair/four',coeff[0],coeff[2],counts[15])
# Two-mode encoding of a centre, Pauli axes on the even sector.
x,y,z=[s.Matrix([[0,1],[1,0]]),s.Matrix([[0,-s.I],[s.I,0]]),s.diag(1,-1)]
kron=s.kronecker_product
u=(x+s.I*y)/2
a=kron(u,s.eye(2)); b=kron(z,u)
X=s.eye(4)-a.H*a-b.H*b; Z=a.H*b.H+b*a
assert X==s.diag(1,0,0,-1) and Z.extract([0,3],[0,3])==x and Z**2==X**2
d,w=s.symbols('D omega', positive=True)
assert s.simplify(1/(2*d+s.I*w)+1/(2*d-s.I*w)-4*d/(4*d**2+w**2))==0
# Independent determinant and trace checks for the particle-conserving double.
gamma=[kron(x,s.eye(2)),kron(z,x),kron(y,s.eye(2)),kron(z,y)]
f=[(gamma[i]+s.I*gamma[i+2])/2 for i in range(2)]
assert s.I*(gamma[0]*gamma[1]+gamma[2]*gamma[3])==2*s.I*(f[0].H*f[1]-f[1].H*f[0])
for R in (x,z):
    E=s.Matrix([[0,1],[-1,0]])
    assert R*E*R==-E
    for D in (x,z):
        T=(D+E)/2
        if D==R:
            assert R*T.T*R==T
            assert T*R==(T*R).T and (T*R)**2==T*R and (T.T*R)**2==T.T*R
        else:assert R*T*R==-T
print('centre encoding, frequency kernel, charge-conserving doubling, two reflection axes OK')
# Hu--Kane (3), G2 as infinitesimal stabilizer of the octonion 3-form.
edges=list(combinations(range(7),2)); triples=list(combinations(range(7),3))
def eps(v):
    return (-1)**sum(a>b for a,b in combinations(v,2))
phi={}
for i in range(7):
    t=(i,(i+1)%7,(i+3)%7)
    phi[tuple(sorted(t))]=eps(t)
def deriv(t,e):
    ans=0
    for i,j in (e,e[::-1]):
        if i in t and j not in t:
            u=tuple(j if a==i else a for a in t)
            ans+= (1 if i<j else -1)*phi.get(tuple(sorted(u)),0)*eps(u)
    return ans
D=s.Matrix([[deriv(t,e) for e in edges] for t in triples])
M=s.Matrix.hstack(*D.nullspace())
P=M*(M.T*M).inv()*M.T
assert M.shape==(21,14) and P==P.T and P*P==P
# Rebuild the generators directly from (4).
L=[]
for j in range(7):
    tri=[(j,j+2),(j+1,j+5),(j+3,j+4)]
    for c in [(1,-1,0),(1,1,-2)]:
        v=s.zeros(21,1)
        for (a,b),r in zip(tri,c):
            a,b=a%7,b%7
            v[edges.index(tuple(sorted((a,b))))]=r*(1 if a<b else -1)
        L.append(v)
assert sum((l*l.T/l.dot(l) for l in L),s.zeros(21))==P
offs=[(a,b,P[i,j]) for i,a in enumerate(edges) for j,b in enumerate(edges) if i!=j and P[i,j]]
assert len(offs)==42 and all(len(set(a+b))==4 for a,b,_ in offs)
print('G2 stabilizer rank',M.cols,'projector entries',Counter(P),'disjoint off-diagonals',len(offs),'example',offs[0])
# Condition for a coordinate subspace of so(7) to be a Lie subalgebra: disjoint cliques.
def parts(n,k):
    if n==0:yield ()
    for a in range(1,min(k,n)+1):
        for p in parts(n-a,a):yield (a,)+p
ranks=sorted(set(sum(comb(m,2) for m in p) for p in parts(7,7)))
assert 14 not in ranks
print('coordinate subalgebra dimensions',ranks)
assert F(3,2)<F(3*3,3+2) and F(7,2)-F(14,5)==F(7,10)
idx=lambda a,b:(a-2*b)%7
assert idx(2,1)==idx(-1,3)==0
assert len({idx(i,j) for i,j in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]})==7
print('central charges and seven-sheet index OK')
