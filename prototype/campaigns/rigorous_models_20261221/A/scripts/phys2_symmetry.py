"""Six-Majorana-site second quantizations and separate bond covariance.
Use the exterior powers at one doubled site, not compressed ribbon matrices."""
import measure
measure.begin()
from math import prod
from itertools import product
import sympy as s
I=s.eye(2);X=s.Matrix([[0,1],[1,0]]);Y=s.Matrix([[0,-s.I],[s.I,0]]);Z=s.diag(1,-1)
R=s.Matrix([[1,-1],[1,1]])/s.sqrt(2)
def group(a,b,g):return s.diag(a,b)*X**g
G=[group(a,b,g) for a,b in product((1,-1),repeat=2) for g in (0,1)]
def chars(A):return (1 if A[0,0] else -1,s.prod(t for t in A if t))
norm=lambda A:R*A*R.T
for A in G:
    assert norm(A) in G and chars(norm(A))==chars(A)[::-1]
    assert chars(A)[0]*chars(A)[1]==A.det()
for A,B,C in product(G,repeat=3):
    assert norm(A*B*C.T)==norm(A)*norm(B)*norm(C).T
print('eight signed permutations, 512 two-end transports and h/l character exchange')
# Fock order 0a,0b,0c,1a,1b,1c. An index bit is occupied, in ascending wedge order.
ann=[]; gamma=[]
for j in range(6):
    c=s.zeros(64)
    for n in range(64):
        if (n>>j)&1:c[n^(1<<j),n]=(-1)**((n%2**j).bit_count())
    ann.append(c)
    gamma.extend([c+c.T,s.I*(c.T-c)])
def exterior(A):
    T=s.zeros(64)
    for n in range(64):
        f={0:s.Integer(1)}
        for j in range(6):
            if not (n>>j)&1:continue
            new={}
            for m,u in f.items():
                for l in range(2):
                    k=3*l+j%3
                    if m&(1<<k):continue
                    r=m|(1<<k)
                    new[r]=new.get(r,0)+u*A[l,j//3]*(-1)**((m>>k).bit_count())
            f=new
        for m,c in f.items():T[m,n]=c
    return T
H=exterior(X);W=exterior(R)
assert W.T*W==s.eye(64)
for j in range(12):
    assert W*gamma[j]*W.T==sum((R[k,j//6]*gamma[j%6+6*k] for k in range(2)),s.zeros(64))
for j in (0,1):
    P=s.I*prod(gamma[6*j:6*j+6])
    assert P==exterior(s.diag(*[(-1 if j==k else 1) for k in (0,1)]))
for n in range(64):
    u,v=n%8,n//8
    assert H[v+8*u,n]==(-1)**(u.bit_count()*v.bit_count())
spin={tuple(A):exterior(A) for A in G}
for A in G:
    assert W*spin[tuple(A)]*W.T==spin[tuple(norm(A))]
    for B in G:assert spin[tuple(A)]*spin[tuple(B)]==spin[tuple(A*B)]
for u,v in product([0,1],repeat=2):
    m=s.diag((-1)**u,(-1)**v)
    assert norm(m) in G
# Every originally occupied argument transforms by a COLUMN of R. Thus O goes to R O R^t.
# Verify the full plane arithmetic, including the bond projectors and both matter lines.
for A in G:
    for v,w in [(s.Matrix([1,0]),s.Matrix([0,1])),(s.Matrix([1,-1])/s.sqrt(2),s.Matrix([1,1])/s.sqrt(2))]:
        r=s.kronecker_product(R,I)
        assert r*s.kronecker_product(A,v*w.T)*r.T==s.kronecker_product(norm(A),v*w.T)
print('all 12 Majorana axes, parity and graded permutation signs, 64 products, both compass lines')
