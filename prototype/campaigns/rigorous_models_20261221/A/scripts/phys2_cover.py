"""Flat connected and disconnected covers, and the 2-colour quantitative cut."""
import measure
measure.begin()
import sympy as s
from itertools import product
from flint import fmpq
from fractions import Fraction as F
from math import prod
X=s.Matrix([[0,1],[1,0]]); Z=s.diag(1,-1); I=s.eye(2); E=X*Z*(-1)
T=[(X+E)/2,(Z+E)/2]
D=[k*u for k in [1,-1] for u in (I,X,Z,X*Z)]
kron=s.kronecker_product
# Change the frame of a single cut plaquette to make its left->right bonds +/-I.
steps=0
for a,b,u,v in product(D,repeat=4):
    f=a*v*b.T*u.T
    h=a*v*b.T
    assert (f==I)==(h==u)
    if f!=I:assert sum(x*x for x in h-u)>=4
    steps+=1
for i,S in enumerate((X,Z)):
    for B in (T[i],T[i].T):
        K=B*S
        for U,V in product(D,repeat=2):
            W=kron(I,K)*kron(U-V,T[1-i])*kron(I,K)
            assert sum(a*a for a in W)==sum(a*a for a in U-V)/4
print('cut plaquettes',steps,'all frame choices and both boundary lines')
# Verify the graph-overlap determinant formulas on unequal halves, with reflections
# on internal axes, rank-one seam, two signed colours, and two boundary seams.
def place(A,i,j,B):
    A[4*i:4*i+4,4*j:4*j+4]=B
    A[4*j:4*j+4,4*i:4*i+4]=-B.T
for mu,R in enumerate((X,Z)):
    U,V=T[mu],T[1-mu]
    K=s.diag(kron(I,U.T*R),kron(I,U.T*R),kron(I,U*R),kron(I,U*R))
    A=s.diag(*([kron(I,E)]*4))
    B=A.copy()
    for j,(l,r,bond) in enumerate([(0,2,U),(1,3,U),(0,1,V),(2,3,V)]):
        place(A,l,r,kron(D[j],bond))
        place(B,l,r,kron(D[(3*j+4)%8],bond))
    assert K*K==K==K.T
    for w in [1,5,64]:
        C=w*s.eye(16)+A;H=w*s.eye(16)+B
        G=K*C.inv()*K;M=K*H.inv()*K
        for c,d,g,m in [(C,H,G,M),(C,C,G,G),(H,H,M,M)]:
            L=c.row_join(K).col_join((-K).row_join(d.T))
            assert L.det(method='domain-ge')==c.det(method='domain-ge')*d.det(method='domain-ge')*(s.eye(16)+m.T*g).det(method='domain-ge')
        J=s.eye(16)
        # Complement projection by the graph in the larger (zero-extended) space
        assert (J+M.T*M)-(J+M.T*G)*(J+G.T*G).inv()*(J+G.T*M)==(M-G).T*(J+G*G.T).inv()*(M-G)
print('18 exact signed determinant tests and six graph-complement identities')
assert 2*18**2<32**2 and F(1,48*4*64**3)>F(1,2**26)
L=160
assert 12*L*L*F(4,5)**L<F(1,2**30) and F((L+1)**2,L**2)*F(4,5)<1
# Pfaffian via alternating row+column elimination.
def pf(A):
    n=len(A);d=fmpq(1)
    for i in range(0,n,2):
        j=next(k for k in range(i+1,n) if A[i][k]!=0)
        if j!=i+1:
            A[i+1],A[j]=A[j],A[i+1]
            for row in A:row[i+1],row[j]=row[j],row[i+1]
            d=-d
        u,v=A[i],A[i+1]; d*=u[i+1]
        for j in range(i+2,n):
            for k in range(j+1,n):
                A[j][k]+=(v[j]*u[k]-u[j]*v[k])/u[i+1]
                A[k][j]=-A[j][k]
    return 1 if d>0 else -1
def perm_sign(a):return (-1)**sum(u>v for i,u in enumerate(a) for v in a[i+1:])
# Commuting signed seam matrices. Exhaust homomorphisms Z^2 -> D8.
L=4
seen=set()
for a,b in product(D,repeat=2):
    if a*b!=b*a:continue
    H=(int(a[0,0]==0),int(b[0,0]==0))
    n=2 if any(H) else 1
    if n==1 and (a[0,0]!=a[1,1] or b[0,0]!=b[1,1]):continue
    sites=list(product(range(L),range(L),range(n)))
    N=len(sites)
    P=[]
    A=[[fmpq(0) for _ in range(2*N)] for _ in range(2*N)]
    for i in range(N):A[2*i][2*i+1]=fmpq(2);A[2*i+1][2*i]=fmpq(-2)
    for m,h in enumerate([a,b]):
        U=s.zeros(N)
        for i,(x,y,k) in enumerate(sites):
            u,v=x+(m==0),y+(m==1)
            M=h if L in (u,v) else I
            l=next(j for j in range(n) if M[k,j])
            sign=int(M[k,l])
            j=sites.index((u%L,v%L,l));U[i,j]=sign
            for r,t in product(range(2),repeat=2):
                val=sign*int(2*T[m][r,t])
                A[2*i+r][2*j+t]=fmpq(val);A[2*j+t][2*i+r]=fmpq(-val)
        assert perm_sign([next(j for j in range(N) if U[i,j]) for i in range(N)])==1
        assert prod(v for v in U if v)!=0 and prod(v for v in U if v)==1
        P.append(U)
    assert P[0]*P[1]==P[1]*P[0]
    # Period generators and holonomies of their sign connection.
    periods=([(L,0),(0,L)] if n==1 else [(2*L,0),(-H[1]*L,L)] if H[0] else [(L,0),(0,2*L)])
    W=[]
    for x,y in periods:
        path=P[0]**x*P[1]**y
        assert path in (s.eye(N),-s.eye(N))
        W.append(int(path[0,0]))
    assert pf(A)==(-1 if W==[1,1] else 1)
    if n==2 and W!=[1,1]:
        deck=P[H.index(1)]**L
        assert all(deck[i,sites.index((u,v,1-k))]!=0 for i,(u,v,k) in enumerate(sites))
        for sig in [-1,1]:
            # No real self-inverse motion label. Rotations come in conjugate pairs.
            for rho in [-1,1]:
                assert (P[0]-s.eye(N)*sig).col_join(P[1]-s.eye(N)*rho).rank()==N
    seen.add((H,tuple(W)))
assert len(seen)==16
print('parities and magnetic translations on',len(seen),'connected-component twist classes incl shear')
print('uniform band margin, connected deck, and rank',3*4//2+3*3)
