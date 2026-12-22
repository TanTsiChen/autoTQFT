"""Two end sites and one link. Check the stabilized spin symmetry on every column.
No many-body diagonalization. Coefficients are integer pairs after clearing powers of 2.
Fermion mode order at one end is 0a,0b,1a,1b with a,b two orbitals.
"""
import budget
from collections import defaultdict
from itertools import product
from flint import fmpz_mat
# Site parity sectors: the two layer parities coincide and equal the row-charge bit.
def bits(n,k,m=1):return (n>>k)&((1<<m)-1)
def par(n):return n.bit_count()&1
def pair(n,i,j):
    return (bits(n,i),bits(n,j))
def swap(n,k):
    i=4*k
    u=bits(n,i,2);v=bits(n,i+2,2)
    return n^((u^v)<<i)^((u^v)<<(i+2)),par(u)*par(v)
# The second label is the power of i. A minus adds two.
def checkgate(row,j,star):
    n,g,s,a,l=row
    if star:
        m,k=swap(n,j)
        on=(m,g^1,s,a,l)
        off=(n,g,s,a^(1<<j),l)
        both=(m,g^1,s,a^(1<<j),l)
        phase=2*k
    else:
        # -i gamma_(A,j) gamma_(B,j+g) on the first real mode of each layer.
        x,y=2*j,4+2*(j^g)
        phase=(3+2*(par(bits(n,0,y))^par(bits(n,0,x))))%4
        m=n^(1<<x)^(1<<y)
        on=(m,g,s,a,l)
        off=(n,g,s^(1<<j),a,l)
        both=(m,g,s^(1<<j),a,l)
    return ((row,0),(on,phase),(off,0),(both,phase+2))
def collect(seq):
    tmp=defaultdict(int)
    for out,p,c in seq:
        tmp[out,p%2]+=(-c if p%4>=2 else c)
    return [(out,p,c) for (out,p),c in tmp.items() if c]
def encode(row):
    f=[(row,0,1)]
    for star in [True,False]:
        for j in range(2):
            f=collect((w,p+q,v) for r,p,v in f for w,q in checkgate(r,j,star))
    return f
# Exterior rotation in each of four (0,1) orbital pairs. Moving one occupied
# mode across intervening modes produces the Jordan-Wigner ordering sign.
def rotation(n):
    ans=[(n,1)]
    active=0
    for x in (0,1,4,5):
        y=x+2
        if bits(n,x)==bits(n,y):continue
        active+=1
        more=[]
        for m,k in ans:
            d=bits(m,y)^bits(m,x+1)
            more.extend([(m,k),(m^(1<<x)^(1<<y),-k if d else k)])
        ans=more
    assert active%2==0
    return [(m,u*(4>>int(active//2))) for m,u in ans]
fock={n:rotation(n) for n in range(256) if not par(n)}
# R O R^t from direct integer arrays, scaling R by sqrt(2).
def link(g,s):return tuple((-1)**bits(s,i) if j==g^i else 0 for i in (0,1) for j in (0,1))
def conjugate(v):
    a,b,c,d=v
    return (a-b-c+d,a+b-c-d,a-b+c-d,a+b+c+d)
G=list(product(range(2),range(4)))
normal={r:next(t for t in G if conjugate(link(*r))==tuple(2*k for k in link(*t))) for r in G}
def turn(row):
    n,g,s,a,l=row
    h,t=normal[g,s]
    return [((m,h,t,l,a),c) for m,c in fock[n]]
def line(row):
    n,g,s,a,l=row
    return [((n,g,s,a,l^3),(-1)**par(s))]
def valid(n,j):return par(bits(n,j,2))==par(bits(n,j+2,2))
states=[(n,g,0,0,par(bits(n,0,2))+2*par(bits(n,4,2))) for n in range(256)
        for g in (0,1) if valid(n,0) and valid(n,4)]
index={state:i for i,state in enumerate(states)}
N=len(states)
assert N==128
E=list(map(encode,states))
byrow=defaultdict(list)
for j,col in enumerate(E):
    for row,p,v in col:byrow[row].append((j,p,v))
def compress(op):
    mat=[fmpz_mat(N,N),fmpz_mat(N,N)]
    for j,col in enumerate(E):
        for r,p,u in col:
            for w,c in op(r):
                for i,q,v in byrow.get(w,()):
                    k=(p-q)%4
                    mat[k%2][i,j]+=u*v*c*(1 if k<2 else -1)
    return mat
I=fmpz_mat(N,N);S=fmpz_mat(N,N);Z=fmpz_mat(N,N)
A=[fmpz_mat(N,N),fmpz_mat(N,N)]
H=[fmpz_mat(N,N),fmpz_mat(N,N)]
for j,(n,g,s,a,l) in enumerate(states):
    I[j,j]=1;Z[j,j]=(-1)**g
    m,k=swap(n,0)
    u,k2=swap(m,1)
    S[index[u,g,0,0,l],j]=(-1)**(k+k2+par(l))
    for p in range(2):
        m,k=swap(n,p)
        H[p][index[m,g^1,0,0,l],j]=(-1)**k
        A[p][j,j]=(-1)**bits(l,p)
zero=fmpz_mat(N,N)
assert compress(lambda row:[(row,1)])==[256*I,zero]
print('128 physical columns, all ancilla and star sectors, E*E=I, distinct expanded rows',len(byrow))
R,J=compress(turn)
assert R.transpose()*R+J.transpose()*J==1024**2*I
assert R.transpose()*J==J.transpose()*R
assert R*R-J*J==1024**2*S and R*J+J*R==zero
for p in range(2):
    for T in (R,J):
        assert T*H[p]==A[p]*T and T*A[p]==H[p]*T
print('U unitary, square = physical simultaneous swap, exchange of both endpoint charges')
P,Q=compress(line)
assert P==P.transpose() and Q==-Q.transpose()
assert P*P-Q*Q==256**2*I and P*Q+Q*P==zero
assert P*R-Q*J==256*R*Z and P*J+Q*R==256*J*Z
for p in range(2):
    for T in (P,Q):
        assert T*H[p]==H[p]*T and T*A[p]==-A[p]*T
print('exact open row-sign Wilson operator equals U (physical Z link) U*, order two')
