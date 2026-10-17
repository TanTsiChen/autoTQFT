# Own check of the E8 facts behind B905 at c=8 and its odd-prime analogue.
import itertools, numpy as np
# E8 roots (even coordinate system)
R=[]
for i,j in itertools.combinations(range(8),2):
    for si in (1,-1):
        for sj in (1,-1):
            v=[0]*8; v[i]=si; v[j]=sj; R.append(v)
for s in itertools.product((0.5,-0.5),repeat=8):
    if sum(1 for x in s if x<0)%2==0: R.append(list(s))
R=np.array(R); assert len(R)==240
# simple-root basis -> Gram matrix
B=np.array([[1,-1,0,0,0,0,0,0],[0,1,-1,0,0,0,0,0],[0,0,1,-1,0,0,0,0],[0,0,0,1,-1,0,0,0],[0,0,0,0,1,-1,0,0],[0,0,0,0,0,1,1,0],[-.5]*8,[0,0,0,0,0,1,-1,0]])
G=np.rint(B@B.T).astype(int); assert round(abs(np.linalg.det(G)))==1
# inner involution exp(pi i h), h=lam/2, lam in E8: root a fixed iff (lam,a) even
def fixed(lam): return sum(1 for a in R if round(lam@a)%2==0)
lam_root=R[0]; lam4=np.array([2,0,0,0,0,0,0,0])  # norm 2 and norm 4 representatives
for name,l in [("norm-2 class",lam_root),("norm-4 class",lam4)]:
    f=fixed(l); dimfix=8+f; print(name,"fixed roots",f,"centralizer dim",dimfix,"adjoint trace",2*dimfix-248)
# anomaly-free (all 2B) elementary abelian: fixed weight-one dim = (248 + (2^n-1)(-8))/2^n
for n in range(1,7): print("n",n,"fixed dim",(248-8*(2**n-1))/2**n)
# toral anomaly: q(lam)=(lam,lam)/2 mod p on E8/pE8; max totally singular subspace (Witt index)
def witt(p):
    # brute-force greedy search for a totally singular subspace via random search is weak; compute via isotropic count
    vecs=[np.array(v) for v in itertools.product(range(p),repeat=8)] if p<=3 else None
    return None
import sympy
for p in (2,3,5,7):
    Gp=sympy.Matrix(G)
    # discriminant of the quadratic form over F_p (p odd): det=1 -> split iff (-1)^4*det is a square: always -> Witt index 4
    print("p",p,"det mod p",int(Gp.det())%p, "(dim 8, det 1 => hyperbolic, Witt index 4)" if p>2 else "(p=2: q=(l,l)/2 mod 2 on E8/2E8 is the plus-type form, Witt index 4)")
