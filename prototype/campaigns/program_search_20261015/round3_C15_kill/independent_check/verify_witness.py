# Independent check of Aristotle's ring-level C15 witness against the CondData identities.
import itertools
# Parent ring C: basis 0=1, 1=X, 2..5 = z1..z4, all self-dual
n=6; U=0; X=1; Z=[2,3,4,5]
def prod(i,j):
    v=[0]*n
    if i==U: v[j]+=1; return v
    if j==U: v[i]+=1; return v
    if i==X and j==X: v[U]+=1; v[X]+=1; [v.__setitem__(z,v[z]+1) for z in Z]; return v
    if i==X or j==X:
        zi=j if i==X else i; v[X]+=1; [v.__setitem__(z,v[z]+1) for z in Z if z!=zi]; return v
    if i==j: v[U]+=1; [v.__setitem__(z,v[z]+1) for z in Z if z!=i]; return v
    v[X]+=1; v[i]+=1; v[j]+=1; return v
NC=[[[prod(i,j)[k] for k in range(n)] for j in range(n)] for i in range(n)]
dual=list(range(n))
# Module ring M: 0=1, 1=rho, rho^2 = 1 + 3 rho
m=2
NM=[[[0]*m for _ in range(m)] for _ in range(m)]
NM[0][0][0]=1; NM[0][1][1]=1; NM[1][0][1]=1; NM[1][1][0]=1; NM[1][1][1]=3
dM=[0,1]
a=[1,1,0,0,0,0]
Fm=[[1,0],[1,1]]+[[0,1]]*4
def chk_ring(N,r,dual):
    for j in range(r):
        for k in range(r):
            assert N[0][j][k]==(j==k) and N[j][0][k]==(j==k)
    for i,j,k,l in itertools.product(range(r),repeat=4):
        assert sum(N[i][j][x]*N[x][k][l] for x in range(r))==sum(N[j][k][x]*N[i][x][l] for x in range(r)),("assoc",i,j,k,l)
    for i,j,k in itertools.product(range(r),repeat=3):
        assert N[i][j][k]==N[k][dual[j]][i] and N[i][j][k]==N[dual[i]][k][j],("frob",i,j,k)
chk_ring(NC,n,dual); chk_ring(NM,m,dM)
assert a[0]==1 and all(a[dual[k]]==a[k] for k in range(n))
assert all(Fm[0][mu]==(mu==0) for mu in range(m))
for i,j,r in itertools.product(range(n),range(n),range(m)):
    assert sum(Fm[i][mu]*Fm[j][nu]*NM[mu][nu][r] for mu in range(m) for nu in range(m))==sum(NC[i][j][k]*Fm[k][r] for k in range(n)),("F_mult",i,j,r)
for i,j in itertools.product(range(n),repeat=2):
    assert sum(Fm[i][mu]*Fm[j][mu] for mu in range(m))==sum(a[k]*NC[j][k][i] for k in range(n)),("F_hom",i,j)
for i,mu,k in itertools.product(range(n),range(m),range(n)):
    assert sum(Fm[i][nu]*NM[nu][mu][r]*Fm[k][r] for nu in range(m) for r in range(m))==sum(Fm[j][mu]*NC[i][j][k] for j in range(n)),("F_module",i,mu,k)
assert all(any(Fm[i][mu] for i in range(n)) for mu in range(m))
MC=max(NC[i][j][k] for i in range(n) for j in range(n) for k in range(n)); MM=max(NM[i][j][k] for i in range(m) for j in range(m) for k in range(m))
print("all identities hold; L*M(C) =",sum(a)*MC," M(C_A) =",MM)
# FP dims sanity
import numpy as np
ev=max(abs(np.linalg.eigvals(np.array([[NC[X][j][k] for k in range(n)] for j in range(n)]))))
print("FPdim X =",ev, " FPdim rho =",(3+13**0.5)/2)
