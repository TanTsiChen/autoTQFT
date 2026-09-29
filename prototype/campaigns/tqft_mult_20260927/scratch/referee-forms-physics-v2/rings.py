# Build explicit rank-one-extension rings, check fusion-ring axioms, FP dims, slack exactly.
import itertools, sympy as sp
def check_ring(N, dual):
    r=len(dual); R=range(r)
    for a in R:
        for b in R:
            for c in R:
                assert N[a][b][c]==N[dual[a]][c][b]==N[c][dual[b]][a], ("reciprocity",a,b,c)
            assert N[a][b][0]==(1 if b==dual[a] else 0)
            assert N[0][a][b]==(1 if a==b else 0) and N[a][0][b]==(1 if a==b else 0)
    for a,b,c,e in itertools.product(R,repeat=4):
        assert sum(N[a][b][x]*N[x][c][e] for x in R)==sum(N[b][c][x]*N[a][x][e] for x in R), ("assoc",a,b,c,e)
    return True
def fpdims(N):
    r=len(N); A=sp.zeros(r,r)
    for b in range(r):
        for c in range(r): A[c,b]=sum(N[a][b][c] for a in range(r))  # sum of all fusion matrices: PF vector = dims
    # compute via eigenvector of N_x for each x: use generic approach: dims satisfy d_a d_b = sum N d_c; solve with PF of sum
    ev=A.eigenvects()
    best=max(ev,key=lambda t: sp.N(t[0]))
    v=best[2][0]; v=v/v[0]
    return [sp.nsimplify(sp.radsimp(x)) for x in v]
def slack(N,dims):
    r=len(N); M=max(N[a][b][c] for a in range(r) for b in range(r) for c in range(r))
    D=sum(x**2 for x in dims)
    return M, sp.radsimp(sp.expand(D-r+2-M*M-M))
def ext(Kmult, Kdims, Kdual, Mx):
    # K fusion given, add X at index len(K)
    rk=len(Kdims); r=rk+1; X=rk
    N=[[[0]*r for _ in range(r)] for _ in range(r)]
    for a in range(rk):
        for b in range(rk):
            for c in range(rk): N[a][b][c]=Kmult[a][b][c]
    for z in range(rk):
        N[z][X][X]=Kdims[z]; N[X][z][X]=Kdims[z]; N[X][X][z]=Kdims[z]
    N[X][X][X]=Mx
    return N, list(Kdual)+[X]
# Rep(S3): 0=1,1=sgn,2=rho
S3=[[[0]*3 for _ in range(3)] for _ in range(3)]
tab={(0,0):{0:1},(0,1):{1:1},(0,2):{2:1},(1,1):{0:1},(1,2):{2:1},(2,2):{0:1,1:1,2:1}}
for (a,b),v in tab.items():
    for c,x in v.items(): S3[a][b][c]=x; S3[b][a][c]=x
for Mx in [1,2,15,16]:
    N,du=ext(S3,[1,1,2],[0,1,2],Mx); check_ring(N,du); dims=fpdims(N)
    print("Rep(S3) u {X}, N_XX^X=%d: dims=%s  (M,slack)=%s"%(Mx,dims,slack(N,dims)))
# Heisenberg check not needed. SU(3)_6 integer certificate:
