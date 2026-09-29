# Independent check: rank-3 fusion rings (self-dual, params a,b,c,e with b^2+c^2 = 1+ac+be;
# non-self-dual forced to Z3). Decide BI exactly; compare with TH classification.
# Also: search integral self-dual rank-3 rings with x,y>=2.
import sympy as sp
from itertools import product

def ring_mats(a,b,c,e):
    # basis 0=1, 1=X, 2=Y ; N[i][j][k] = N_{ij}^k
    N=[[[0]*3 for _ in range(3)] for _ in range(3)]
    for i in range(3):
        N[0][i][i]=1; N[i][0][i]=1
    N[1][1]=[1,a,b]; N[1][2]=[0,b,c]; N[2][1]=[0,b,c]; N[2][2]=[1,c,e]
    return N

def check_axioms(N):
    r=3; star=[0,1,2]
    for a,b,c in product(range(r),repeat=3):
        if N[a][b][c]!=N[star[a]][c][b]: return False
        if N[a][b][c]!=N[c][star[b]][a]: return False
    for a,b,d in product(range(r),repeat=3):
        # (ab)c vs a(bc) coefficient of d for all c
        for c in range(r):
            l=sum(N[a][b][e]*N[e][c][d] for e in range(r))
            rr=sum(N[b][c][e]*N[a][e][d] for e in range(r))
            if l!=rr: return False
    return True

def bi_sign(N):
    r=3
    L=[sp.Matrix(r,r,lambda k,j: N[a][j][k]) for a in range(r)]
    C=sum((L[a]*L[a].T for a in range(r)), sp.zeros(r,r))
    M=max(N[a][b][c] for a,b,c in product(range(r),repeat=3))
    t=sp.Symbol('t')
    p=sp.Poly(C.charpoly(t).as_expr(),t)
    # D = largest real root; BI iff D >= M^2+M+r-2
    thr=M*M+M+r-2
    roots=sp.Poly(p,t).real_roots()
    D=max(roots)
    # exact comparison
    diff=sp.nsimplify(D-thr) if False else None
    s=sp.sign(sp.N(D-thr,80))
    # exact: count roots > thr
    nabove=p.count_roots(thr, sp.oo) if True else None
    # D >= thr iff largest root >= thr iff (p(thr)==0 and thr is root) or count roots in (thr,oo) >0
    exact_ok = (p.eval(thr)==0) or (sp.Poly(p,t).count_roots(thr,None)>0)
    return M, exact_ok, D

viol=[]; integral=[]
B=30
for a,b,c,e in product(range(B+1),repeat=4):
    if b*b+c*c!=1+a*c+b*e: continue
    N=ring_mats(a,b,c,e)
    assert check_axioms(N)
    M,ok,D=bi_sign(N)
    if not ok: viol.append((a,b,c,e,M))
print("violators (a,b,c,e,M):",viol)
# classification prediction: R(Z2,M) M>=5 i.e. (0,0,1,M) or (M,1,0,0) (swap X,Y)
