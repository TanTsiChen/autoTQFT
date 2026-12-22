"""Independent two-cut check using exact Schur determinants on short strips."""
import budget
from flint import fmpq_mat as Mat, fmpq as Q
from itertools import product
# N horizontal cells of a zigzag strip, both sheet labels included.
N=4
def slab(chi,branch,neg):
    # boundary numbering: p stubs on A, q stubs on B. Internal ports 0,1,2
    # and p/q on each direction 1,2.
    H=Mat(24*N,24*N)
    def idx(layer,i,r):return (layer*N+i%N)*2+r
    def put(a,b,s):
        assert not H[a,b]
        H[a,b]=s;H[b,a]=-s
    for i,r in product(range(N),range(2)):
        for v,u in [(1,0),(4,1)]:
            sign=-1 if (i,u) in chi else 1
            for k in range(3):
                put(idx(v+k,i,r),idx(v+(k+1)%3,i,r),sign)
        put(idx(1,i,r),idx(0,i,r),1)
        put(idx(11,i,r),idx(4,i,r),1)
        for a in (1,2):
            p=7+2*(a-1)
            put(idx(1+a,i,r),idx(p,i,r),1)
            put(idx(p,i,r),idx(p+1,i,r),1)
            put(idx(p+1,i,r),idx(4+a,i+(a==1),r^((a,i) in branch)),-1 if (a,i,r) in neg else 1)
    assert H.transpose()==-H
    return H
def identity(m):
    a=Mat(m,m)
    for i in range(m):a[i,i]=1
    return a
A=slab({(0,0),(2,1)},{(1,2)},{(2,0,1)})
# In reflected coordinates of the lower half all bond arrows have reversed.
B=-slab({(1,0)},set(),{(1,2,0)})
n=A.nrows()
ix=[*range(2*N),*range(n-2*N,n)]
S=identity(len(ix));S0=identity(n)
for i in range(2*N):S[i,i]=S0[i,i]=-1
def full(K,L):
    # identify boundary nodes as the matching p,q pairs
    mat=Mat(2*n,2*n)
    for i,j in product(range(n),repeat=2):
        mat[i,j]=K[i,j];mat[n+i,n+j]=L[i,j]
    for j,i in enumerate(ix):
        mat[i,n+i]=S[j,j];mat[n+i,i]=-S[j,j]
    return mat
def op(K,w):return w*identity(K.nrows())-K
def end(T):
    R=T.inv()
    return Mat([[R[i,j] for j in ix] for i in ix])
for w in [Q(3,2),Q(7)]:
    I=identity(len(ix))
    M=op(A,w);H=op(B,w)
    X=end(M).transpose();Y=S*end(H)*S
    z=op(full(A,B),w).det()
    a=op(full(A,-S0*A*S0),w).det()
    b=op(full(-S0*B*S0,B),w).det()
    assert z==M.det()*H.det()*(I+X.transpose()*Y).det()
    assert a==M.det()**2*(I+X.transpose()*X).det()
    assert b==H.det()**2*(I+Y.transpose()*Y).det()
    U=(I+Y.transpose()*Y).inv()*(Y-X).transpose()*(I+X*X.transpose()).inv()*(Y-X)
    assert z*z<a*b and (I-U).det()==z*z/(a*b)
    # trace inequality after inverse weighting
    assert sum(U[i,i] for i in range(len(ix)))>=sum(t*t for t in (Y-X).entries())/(1+1/w**2)**2
    print('frequency',w,'two-seam determinant, overlap, strictness, remainder passed')

