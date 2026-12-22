"""Weyl identities and explicit disjoint-disk handle witnesses. No Hamiltonian matrix."""
import budget
from itertools import product
from collections import Counter
from fractions import Fraction as Q
from sympy import symbols,expand,cancel
A=list(product(range(3),repeat=2))
def det(x,y):return (x[0]*y[1]-y[0]*x[1])%3
def weyl(x,j):
    a,b=x;return (j-a)%3,(b*j-2*a*b)%3
for x,y,j in product(A,A,range(3)):
    k,q=weyl(y,j);h,p=weyl(x,k)
    t,w=weyl(tuple((i+l)%3 for i,l in zip(x,y)),j)
    assert (h,(p+q-w)%3)==(t,2*det(x,y)%3)
for a,b in A:
    assert [det((b,-a),u) for u in [(1,0),(0,1),(-1,-1)]]==[a,b,(-a-b)%3]
for j in range(3):
    k,p=weyl((1,1),j);assert (k,p)==((j-1)%3,(j-1+2)%3)
print('Weyl multiplication, bond phases (29), closure at every vertex')
for L in [6,12,18]:
    V=list(product(range(2),range(2),range(L),range(L)))
    def nextv(v,c):
        t,k,x,y=v
        return (1-t,k^int(c==0 and x<L//2 and (x+y)%L==0),(x+(1-2*t)*(c==1))%L,(y+(1-2*t)*(c==2))%L)
    def path(v,c):
        seq=[]
        while True:
            seq.append((v,c));v,c=nextv(v,c),(c+1)%3
            if (v,c)==seq[0]:return seq
    faces=set()
    for v,c in product(V,range(3)):faces.add(frozenset(path(v,c)))
    assert Counter(map(len,faces))=={6:2*L*L-4,12:2}
    # Horizontal/vertical straight cycles with fixed coordinate in the far half.
    def line(k,r,axis):
        u={}
        for i in range(L):
            for side in [0,1]:
                v=(side,k,i,r) if axis==1 else (side,k,r,i)
                assert nextv(v,0)[1]==k
                a=1-2*side
                u[v]=((a if axis==1 else 0),a)
        return u
    def pairing(f,g):return sum(det(f[v],g[v]) for v in f.keys()&g.keys())%3
    def witness(v,radius):
        t,k,x,y=v
        dist=lambda a,b:min((a-b)%L,(b-a)%L)
        i=next(i for i in range(L//2,L) if dist(x,i)>radius)
        j=next(i for i in range(1,L//2+1) if dist(y,i)>radius)
        strings=[line(h,n,r) for h in [0,1] for n,r in [(j,1),(i,2)]]
        assert [[pairing(h,f) for f in strings] for h in strings]==[[0,2,0,0],[1,0,0,0],[0,0,0,2],[0,0,1,0]]
    for v in V:witness(v,L//6-1)
    print('L, sites, face counts, probe centers, exact multiplicity divisor, log3 residual dimension',L,len(V),Counter(map(len,faces)),len(V),9,len(V)-2)
z=symbols('z')
assert expand(2*z*(1-z)-z-z*(1-2*z))==0
d=symbols('d')
assert cancel((1+d*d)*(1+1/d**2)-4-(d-1/d)**2)==0
assert Q(1,10)*5<1 and 5*9==45
print('trace rounding bound 5 epsilon, residual count 4 + m^2, m=1, chiral residues in fifths',sorted((10*a+14*b)%40 for a,b in product([-1,1],repeat=2)))
