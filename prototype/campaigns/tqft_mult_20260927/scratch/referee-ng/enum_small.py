# Independent brute-force enumeration of small fusion rings (Frobenius reciprocity via orbits, exact assoc),
# then exact sympy decision of the budget M^2+M <= D-r+2, compared with the REDUCTION prediction.
import itertools, numpy as np, sympy as sp, sys
def orbits(r, dual):
    # N_{ab}^c = T[a,b,dual[c]] with T invariant under cyclic rotation and (a,b,c)->(dual c, dual b, dual a)
    seen={}; orbs=[]
    for tr in itertools.product(range(r),repeat=3):
        if tr in seen: continue
        stack=[tr]; orb=set()
        while stack:
            x=stack.pop()
            if x in orb: continue
            orb.add(x); a,b,c=x
            stack += [(b,c,a),(dual[c],dual[b],dual[a])]
        for x in orb: seen[x]=len(orbs)
        orbs.append(orb)
    return orbs
def build(r,dual,L):
    orbs=orbits(r,dual); fixed={}; free=[]
    for i,o in enumerate(orbs):
        if any(0 in x for x in o):
            a,b,c=next(x for x in o if 0 in x)
            # T[0,b,c]=N_{0b}^{dual c}=delta(b,dual c)
            if a==0: val=int(b==dual[c])
            elif b==0: val=int(c==dual[a])
            else: val=int(a==dual[b])
            fixed[i]=val
        else: free.append(i)
    return orbs,fixed,free
def rings(r,dual,L):
    orbs,fixed,free=build(r,dual,L)
    for vals in itertools.product(range(L+1),repeat=len(free)):
        T=np.zeros((r,r,r),dtype=np.int64)
        assign=dict(fixed); assign.update(zip(free,vals))
        for i,o in enumerate(orbs):
            for (a,b,c) in o: T[a,b,c]=assign[i]
        N=T[:,:,dual]  # N[a,b,c]=T[a,b,dual c]
        lhs=np.einsum('abe,ecf->abcf',N,N); rhs=np.einsum('bce,aef->abcf',N,N)
        if np.array_equal(lhs,rhs): yield N
def analyze(N,dual):
    r=N.shape[0]
    Lmat=sp.Matrix(sum(N[a] for a in range(r)).tolist())  # PF vector of sum of L_a^T? use FPdim via character
    # FPdim: largest eigenvalue eigenvector of L_x = N[x] (matrix y->z); use numeric pre-screen then exact via minimal poly
    Ms=[np.array(N[a],dtype=float) for a in range(r)]
    S=sum(Ms)
    w,v=np.linalg.eig(S.T); i=np.argmax(w.real); vec=np.abs(v[:,i].real); vec=vec/vec[0]
    d=[]
    for a in range(r):
        wa=np.linalg.eigvals(Ms[a]); 
        # exact: d_a is root of charpoly of N[a]; pick root closest to numeric
        cp=sp.Matrix(N[a].tolist()).charpoly(sp.Symbol('x')).as_expr()
        roots=[rt for rt in sp.Poly(cp,sp.Symbol('x')).real_roots()]
        best=min(roots,key=lambda rt: abs(float(rt)-vec[a]))
        d.append(best)
    M=int(N.max()); D=sum(sp.expand(x**2) for x in d)
    slack=sp.nsimplify(D-r+2-M*M-M) if False else (D-r+2-M*M-M)
    fl=float(slack)
    if abs(fl)<0.05:
        sgn=sp.sign(sp.simplify(slack))
    else: sgn=1 if fl>0 else -1
    return d,M,sgn,fl
def predicted_violator(N,d):
    r=N.shape[0]
    for X in range(1,r):
        A=[y for y in range(r) if y!=X]
        if any(N[y,z,X] for y in A for z in A): continue
        # A integral sub-ring: FPdim(A), rank
        NA=sum(sp.expand(d[y]**2) for y in A); NA=sp.nsimplify(NA)
        kap=int(N[X,X,X])
        if NA.is_integer and kap>=3*int(NA)-len(A)+1: return True
    return False
if __name__=='__main__':
    cfgs=[(3,[0,1,2],12),(3,[0,2,1],12),(4,[0,2,1,3],9),(4,[0,1,2,3],4)]
    for r,dual,L in cfgs:
        cnt=0; viol=[]; mism=0
        for N in rings(r,dual,L):
            cnt+=1
            d,M,sgn,fl=analyze(N,dual)
            pv=predicted_violator(N,d)
            if (sgn<0)!=pv: mism+=1; print('MISMATCH',N.tolist(),fl)
            if sgn<0: viol.append((M,[str(x) for x in d]))
        print('rank',r,'dual',dual,'L',L,': rings',cnt,' violators',len(viol),' mismatches',mism)
        for v in viol[:40]: print('   ',v)
        sys.stdout.flush()
