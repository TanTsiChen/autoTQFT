# Independent computation of max fusion multiplicity of D(G) (and of (Vec_G)^H) for G=S_n.
# Characters of centralizers via Burnside's class-matrix eigenvector method (numerical, rounded).
import itertools, numpy as np, sys
nn=int(sys.argv[1]) if len(sys.argv)>1 else 6
P=list(itertools.permutations(range(nn))); idx={p:i for i,p in enumerate(P)}; N=len(P)
T=np.array([[idx[tuple(p[q[i]] for i in range(nn))] for q in P] for p in P],dtype=np.int32)
e=idx[tuple(range(nn))]
inv=np.array([int(np.where(T[i]==e)[0][0]) for i in range(N)])
COM=(T==T.T)
def conj_classes(sub):
    sub=set(sub); seen=set(); cls=[]
    for g in sorted(sub):
        if g in seen: continue
        c={int(T[T[h,g],inv[h]]) for h in sub}; seen|=c; cls.append(sorted(c))
    return cls
def char_table(sub):
    sub=sorted(sub); cls=conj_classes(sub); r=len(cls); order=len(sub)
    where={g:i for i,c in enumerate(cls) for g in c}
    # class multiplication constants
    Ms=[]
    for j in range(r):
        M=np.zeros((r,r))
        for i in range(r):
            for x in cls[i]:
                for y in cls[j]:
                    M[i,where[int(T[x,y])]]+=0  # placeholder
        Ms.append(M)
    # build properly: (C_i C_j) = sum_k a_ijk C_k ; a_ijk = #{(x,y) in Ci x Cj : xy = z} for fixed z in Ck
    A=np.zeros((r,r,r))
    for i in range(r):
        for j in range(r):
            for k in range(r):
                z=cls[k][0]
                A[i,j,k]=sum(1 for x in cls[i] if where.get(int(T[inv[x],z]),-1)==j)
    rng=np.random.default_rng(1); w=rng.normal(size=r)
    Mm=sum(w[j]*A[:,j,:] for j in range(r))   # acts on class-function coords
    vals,vecs=np.linalg.eig(Mm)
    chars=[]
    sizes=np.array([len(c) for c in cls])
    for t in range(r):
        v=vecs[:,t]; # v_k proportional to |C_k| chi(k)/chi(1)
        omega=v/v[where[e]] if True else v
        # normalize: omega_k = |C_k| chi_k / chi_1  ;  chi_1^2 = order / sum_k |omega_k|^2/|C_k|
        s=np.sum(np.abs(omega)**2/sizes)
        d=np.sqrt(order/s)
        chi=omega*d/sizes
        chars.append(chi)
    chars=np.array(chars)
    # sanity: orthogonality
    G=(chars*sizes)@chars.conj().T/order
    assert np.allclose(G,np.eye(r),atol=1e-6), "orthogonality failed"
    return cls, where, chars
classes=conj_classes(range(N))
rep=[c[0] for c in classes]
cent={a:[g for g in range(N) if COM[a,g]] for a in rep}
tables={a:char_table(cent[a]) for a in rep}
# conjugator t_g with g = t a t^-1
clsof={}; conjr={}
for ci,c in enumerate(classes):
    a=rep[ci]
    for t in range(N):
        g=int(T[T[t,a],inv[t]])
        if g not in conjr: conjr[g]=t; clsof[g]=ci
def chi_at(ci, rho, g, k):
    # character of rho (irrep of C(rep)) transported to point g, evaluated at k in C(g)
    a=rep[ci]; t=conjr[g]; kk=int(T[T[inv[t],k],t]); cls,where,chars=tables[a]
    return chars[rho][where[kk]]
best=0; arg=None
R=len(classes)
for ia in range(R):
    for ib in range(R):
        for ic in range(R):
            a=rep[ia]; c=rep[ic]
            g1s=[g for g in classes[ia] if clsof.get(int(T[inv[g],c]))==ib]
            if not g1s: continue
            g2s=[int(T[inv[g],c]) for g in g1s]
            ks=cent[c]
            nr=[len(tables[rep[x]][2]) for x in (ia,ib,ic)]
            acc=np.zeros((nr[0],nr[1],nr[2]),dtype=complex)
            for k in ks:
                fixed=[(g1,g2) for g1,g2 in zip(g1s,g2s) if COM[k,g1] and COM[k,g2]]
                if not fixed: continue
                v1=np.array([[chi_at(ia,r1,g1,k) for r1 in range(nr[0])] for g1,g2 in fixed])
                v2=np.array([[chi_at(ib,r2,g2,k) for r2 in range(nr[1])] for g1,g2 in fixed])
                s=np.einsum('pi,pj->ij',v1,v2)
                v3=np.array([chi_at(ic,r3,c,k) for r3 in range(nr[2])]).conj()
                acc+=np.einsum('ij,k->ijk',s,v3)
            acc/=len(ks)
            Nint=np.rint(acc.real); assert np.allclose(acc,Nint,atol=1e-6)
            m=Nint.max()
            if m>best: best=m; arg=(ia,ib,ic)
print("n",nn,"rank-classes",R,"max multiplicity of D(S_n):",int(best),"at class triple",arg)
