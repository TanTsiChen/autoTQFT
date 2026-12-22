"""Independent exact spin, reflection, gauge and flat parity tests. No spectra."""
import measure
measure.begin()
import json
from pathlib import Path
import sympy as sy
from sympy import I, eye, zeros, Matrix, kronecker_product as tensor, sqrt
from itertools import product, combinations
from fractions import Fraction as Q
X=Matrix([[0,1],[1,0]])
Y=Matrix([[0,-I],[I,0]])
Z=Matrix.diag(1,-1)
E=I*Y
Id=eye(2)
def op(s):
    return tensor(*[dict(X=X,Y=Y,Z=Z,I=Id)[i] for i in s])
pauli=[op('XI'),-op('XZ'),(op('ZX')-op('IY'))/sqrt(2),(op('ZY')-op('IX'))/sqrt(2)]
polar=-op('ZZ')
def check(m):
    assert m.expand()==zeros(*m.shape)
for p in pauli:
    check(p-p.H)
    check(p*p-eye(4))
    check(p*polar+polar*p)
    assert p.trace()==0
for i,j in combinations(range(4),2):
    h=pauli[i]*pauli[j]-pauli[j]*pauli[i]
    check(h.H*h-(0 if i//2==j//2 else 2)*eye(4))
file=json.loads(Path("results/phys_model.json").read_text())
assert file['compass_steps']=={'A236':[[1,0],[0,1]],'A237':[[1,1],[-1,1]],'A240':[[2,0],[0,2]]}
assert file['sites']['q']['offset_halves']==[0,0] and file['sites']['s']['offset_halves']==[1,1]
assert len(file['pairs'])==6
assert [p['shift'] for p in file['pairs'][:2]]==['a','b']
assert set(tuple(p['shift']) for p in file['pairs'][2:])==set(product((-1,0),repeat=2))
for j,row in enumerate(file['pairs']):
    if j<2:
        assert row['target']=='q'
        ref=-4*tensor(pauli[2*j],pauli[2*j+1])
    else:
        assert row['target']=='s'
        ref=tensor(polar,Z)
    check(ref-sum((c*tensor(op(u),op(w) if len(w)==2 else Z) for c,u,w in row['entries']),zeros(*ref.shape)))
    if j>=2:assert all(w=='Z' for _,_,w in row['entries'])
print('all six printed physical pairs and squared commutator invariants pass')
for U,flip in [(op('ZX'),0),(op('IX'),1)]:
    check(U*polar.conjugate()*U.H+polar)
    for j,p in enumerate(pauli):
        check(U*p.conjugate()*U.H-(-1)**(j==flip)*p)

# Start from a binary Fock basis, independently intertwine to the printed quartet.
b1,b2,b3,b4,c,d=gam=[op(s) for s in ('XII','YII','ZXI','ZYI','ZZX','ZZY')]
D=I*b1*b2*b3*b4*c*d
assert D==op('ZZZ')
rows=[j for j in range(8) if D[j,j]==1]
def restrict(m):return m.extract(rows,rows)
G=[restrict(I*b*c) for b in gam[:4]]
coords=[op(s) for s in ('XI','YI','ZX','ZY')]
# With vec in row-major order, G W = W Gamma.
ns=Matrix.vstack(*[tensor(g,eye(4))-tensor(eye(4),a.T) for g,a in zip(G,coords)]).nullspace()
assert len(ns)==1
W=ns[0].reshape(4,4)
check(W.H*W-(W.H*W)[0,0]*eye(4))
check(restrict(I*c*d)*W-W*polar)
v=[Matrix(t) for t in [(1,0),(0,1),(1/sqrt(2),-1/sqrt(2)),(1/sqrt(2),1/sqrt(2))]]
L=[t[0]*c+t[1]*d for t in v]
ports=[I*b*l for b,l in zip(gam,L)]
for j,p in enumerate(ports):
    check(p*D-D*p)
    check(restrict(p)*W-W*pauli[j])
# Quarter-turn in feature space, both real rotations must preserve D.
O=Matrix([[1,1],[-1,1]])/sqrt(2)
R=zeros(4)
for j,(k,s) in enumerate([(2,1),(3,1),(1,-1),(0,1)]):
    check(O*v[j]-s*v[k])
    R[k,j]=s
assert R.det()==O.det()==1 and R**4==-eye(4) and O**4==-eye(2)

# Two-site identity in a single fermionic Fock convention, including a Klein factor.
T=[v[0]*v[1].T,v[2]*v[3].T]
for j in (0,2):
    u=I*tensor(gam[j]*D,gam[j+1])
    hop=I*tensor(L[j]*D,L[j+1])
    check(u*hop+tensor(ports[j],ports[j+1]))
    check(u*hop-hop*u)
    check(u*tensor(D,eye(8))+tensor(D,eye(8))*u)
    check(u*tensor(eye(8),D)+tensor(eye(8),D)*u)
    # Local Gauss-preserving gate. Semidirect product with link Pauli:
    # conjugation reduces to the two possible commuting eigenvalues of u.
    for eig in (-1,1):
        V=(Id+eig*Z*X)/sqrt(2)
        check(V*X*V.H-eig*Z)
        check(V.H*Z*V-eig*X)
print('JW +D quartet, four printed involutions, staggered antiunitary, proper quarter-turn, both two-site signs and dimer rotation pass')

for j,S in enumerate((X,Z)):
    t=T[j]
    check(2*t-S-E)
    check(S*E*S+E)
    check(S*t.T*S-t)
    check(S*T[1-j]*S+T[1-j])
    for r in (t,t.T):
        K=r*S
        check(K-K.T)
        check(K*K-K)
        assert K.trace()==1
    check(t*S+t.T*S-Id)
assert (T[0]*T[1]*T[0].T*T[1].T).trace()==-sy.Rational(1,4)
m,x,y,a,b=sy.symbols('m x y a b', real=True)
A=m*E+T[0]*(x+I*a)-T[0].T*(x-I*a)+T[1]*(y+I*b)-T[1].T*(y-I*b)
check(A-I*(a*X+(m+x+y)*Y+b*Z))
check(A*A+((m+x+y)**2+a*a+b*b)*Id)
assert sy.expand(((1+x+y)**2+2-x*x-y*y)-1-2*(1+x)*(1+y))==0
for s in (-1,1):
    deg=sum(-x*y for x,y in product((-1,1),repeat=2) if s+x+y>0)
    assert deg==s
print('reflections, oriented square trace, symbol, gap identity and pole degrees pass')

# Exact polynomial identity (4) on a cylinder of circumference four and width two.
# Heterogeneous masses, a nontrivial link field, both possible cuts.
def sample(direction):
    U,Tperp=T[direction],T[1-direction]
    S=(X,Z)[direction]
    skew=zeros(16)
    def place(i,j,h):
        skew[2*i:2*i+2,2*j:2*j+2]=h
        skew[2*j:2*j+2,2*i:2*i+2]=-h.T
    def at(x,y):return 2*x+y
    for x,y in product(range(4),range(2)):
        i=at(x,y)
        place(i,i,sy.Rational([1,-1,0,2,-2,-1,1,0][i],2)*E)
        place(i,at((x+1)%4,y),(-1 if x==3 or (x==2 and y==0) else 1)*U)
        if y==0:place(i,i+1,(-1 if x==1 else 1)*Tperp)
    perm=Matrix.diag(eye(8),tensor(X,Id,S))
    skew=perm*skew*perm.T
    K=skew[:8,8:]
    check(K-Matrix.diag(U.T*S,U.T*S,U*S,U*S))
    # Four rational unit axes up to a normalization, folded into B,C by congruence.
    u=Matrix.hstack(2*v[2*direction+1],2*v[2*direction])
    if direction:u=u/sqrt(2)
    basis=Matrix.diag(u,u,u,u)
    K=basis.T*K*basis
    assert K.is_diagonal() and K.rank()==4
    t=sy.Symbol('t')
    B=basis.T*(skew[:8,:8]+t*eye(8))*basis
    C=basis.T*(skew[8:,8:].T+t*eye(8))*basis
    def det(A,B):
        return Matrix.vstack(Matrix.hstack(A,K),Matrix.hstack(-K,B.T)).det(method='domain-ge')
    targets=[det(B,C),det(B,B),det(C,C)]
    support=[k for k in range(8) if K[k,k]]
    acc=[0,0,0]
    for n in range(5):
        sets=list(combinations(support,n))
        for p,q in product(sets,repeat=2):
            # Complementary minors include equal sign factors which cancel.
            pr=[j for j in range(8) if j not in p]
            qr=[j for j in range(8) if j not in q]
            l,r=(h.extract(qr,pr).det(method='domain-ge') for h in (B,C))
            coeff=sy.prod(K[j,j] for j in p+q)
            for k,z in enumerate((l*r,l*l,r*r)):acc[k]+=coeff*z
    for a,b in zip(acc,targets):assert sy.expand(a-b)==0
for direction in (0,1):sample(direction)
print('two two-seam cylinders, six degree-16 determinant polynomials by complementary minors pass')

# Pfaffian sign, via rational alternating Gaussian elimination, of the real
# skew hopping at fixed signs. No eigenvectors, energies or diagonalization.
def pf_sign(mat):
    n=len(mat)
    sign=1
    for i in range(0,n,2):
        k=next(j for j in range(i+1,n) if mat[i][j])
        if k!=i+1:
            mat[k],mat[i+1]=mat[i+1],mat[k]
            for row in mat:row[k],row[i+1]=row[i+1],row[k]
            sign=-sign
        t=mat[i][i+1]
        sign*=1 if t>0 else -1
        for a in range(i+2,n):
            for b in range(a+1,n):
                mat[a][b]-=(mat[i][a]*mat[i+1][b]-mat[i][b]*mat[i+1][a])/t
                mat[b][a]=-mat[a][b]
    return sign

def flat(L,H,m,hx,hy):
    n=2*L*H
    out=[[Q(0)]*n for _ in range(n)]
    for x,y in product(range(L),range(H)):
        i=2*(x+L*y)
        out[i][i+1]=Q(2*m);out[i+1][i]=Q(-2*m)
        for j,r,t in [(2*((x+1)%L+L*y),hx if x==L-1 else 1,2*T[0]),
                      (2*(x+L*((y+1)%H)),hy if y==H-1 else 1,2*T[1])]:
            for u,w in product(range(2),repeat=2):
                out[i+u][j+w]=Q(r*int(t[u,w]))
                out[j+w][i+u]=-out[i+u][j+w]
    return pf_sign(out)

for L,H in [(4,4),(8,4)]:
    # Directly reorder Majorana words for product of all u's and matter parities.
    slots=[]
    for j in range(L*H):
        x,y=j%L,j//L
        slots.extend([6*j,6*((x+1)%L+L*y)+1,6*j+2,6*(x+L*((y+1)%H))+3,6*j+4,6*j+5])
    assert sorted(slots)==list(range(6*L*H))
    assert sum(a>b for i,a in enumerate(slots) for b in slots[i+1:])%2==0
    for s in (-1,1):
        signs=[flat(L,H,s,*twist) for twist in product((1,-1),repeat=2)]
        assert signs==[-1,1,1,1]
        print('sheet',L,H,'mass',s,'PP PA AP AA',signs)

