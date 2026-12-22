"""Independent local checks, no many-body spectrum, no construction imports."""
import budget
from itertools import product, permutations
from collections import defaultdict
import sympy as s
L=4
def corners(i,j,a):return (i%L,j%L,a)
V={}; spin=set(); touch=defaultdict(list); F=defaultdict(list)
# Corner = (side,i,j,port), P = ('P',corner), slot 0 internal, 1 external
for i,j,a in product(range(L),range(L),range(3)):
    for side in 'AB':
        u=(side,i,j,a)
        w=(side,i,j,(a+1)%3)
        V[u,0]=(u,w,'XY'); F[side,i,j].append((u,0))
    v=('A',i,j,a);w=('B',*corners(i+(a==1),j+(a==2),a));t=('T',i,j,a)
    V[v,1]=v,t,'ZZ'
    V[w,1]=t,w,'ZZ'
for bit,(v,w,op) in V.items():
    touch[v].append(bit);touch[w].append(bit)
    spin.update((v,w))
assert len(spin)==9*L**2 and len(V)==12*L**2
for u in spin:
    assert len(touch[u])==(2 if u[0]=='T' else 3) and len({v for v,i in touch[u]})==2
    for tri,edges in F.items():
        assert len(set(edges)&set(touch[u]))%2==0
for bit,(v,w,op) in V.items():
    for tri in F:
        anti=sum(p!='Z' and z[:3]==tri for z,p in zip([v,w],op))
        assert anti%2==0
print('incidence and every star/triangle overlap on 4x4:',len(V),'link selectors,',len(spin),'stars,',len(F),'triangles')
# Pauli swap signs directly as integer monomial matrices on the 3-site patch.
def pauli(a,r,b):
    return b^(1<<r if a!='Z' else 0), (int(a=='Y')+2*(a!='X')*((b>>r)&1))%4
def bond(n,op):
    v,w,g=n
    for r in [0,1]:
        x,a=pauli(op[0],r,v)
        y,b=pauli(op[1],r^(g&1),w)
        yield (x,y,g),(a+b)%4
def gate(state,pos,flip=True):
    z=list(state)
    z[pos]=(z[pos]>>1)+2*(z[pos]%2)
    z[2]^=flip
    return tuple(z)
bad=0
for op,n,pos in product(('XY','ZZ'),product(range(4),repeat=3),(0,1)):
    assert gate(gate(n,pos),pos)==n
    assert sorted(bond(gate(n,pos),op))==sorted((gate(x,pos),p) for x,p in bond(n,op))
    bad+=sorted(bond(gate(n,pos,False),op))!=sorted((gate(x,pos,False),p) for x,p in bond(n,op))
assert bad
print('both lifted axes and both endpoints exact, slots with spectator; dropping link flip fails for',bad,'cases')
# All matchings, including the single six-cycle. Compute internal product phases.
for bits in product(range(2),repeat=3):
    factors=[(v,r,(v+1)%3,r^bits[v]) for v in range(3) for r in range(2)]
    for spins in product(range(4),repeat=3):
        out=list(spins);p=0
        for v,r,w,q in reversed(factors):
            out[v],a=pauli('X',r,out[v])
            out[w],b=pauli('Y',q,out[w])
            p+=a+b
        parity=sum(x.bit_count() for x in spins)
        assert out==list(spins) and (p+2*parity)%4==2
print('all triangle matchings: ordered internal product = -W, including odd lifts')
# Single-site representation on four Majoranas. Pauli Y is standard.
I=s.eye(2);X=s.Matrix([[0,1],[1,0]]);Y=s.Matrix([[0,-s.I],[s.I,0]]);Z=s.diag(1,-1)
gam=[s.kronecker_product(a,b) for a,b in [(X,I),(Y,I),(Z,X),(Z,-Y)]]
b,c,f,g=gam
E=s.diag(1,0,0,1)
assert b*c*f*g==2*E-s.eye(4)
sx,sy,sz=[s.I*a*g for a in gam[:3]]
assert E*sx*sy==s.I*E*sz
assert E*b*f==E*c*g and E*b*f*f*g==-E*f*g*b*f
assert all(a*E==E*a for a in (sx,sy,sz,b*f,c*g,f*g))
print('four-Majorana constraint, corner chirality, both T port representations')
# Exterior algebra on four complex modes, grouped by sheet; second quantization.
rot=s.Matrix([[1,-1],[1,1]])/s.sqrt(2);U=s.Matrix([[0,1],[1,0]])
B=[s.diag(a,b)*U**g for a,b,g in product((-1,1),(-1,1),(0,1))]
def wedge(v):
    m=s.kronecker_product(v,I)
    occ=[[j for j in range(4) if i>>j&1] for i in range(16)]
    return s.Matrix(16,16,lambda i,j:0 if len(occ[i])!=len(occ[j]) else m.extract(occ[i],occ[j]).det())
def h(v):return 1 if v[0,0] else -1
def l(v):return (v[0,0]+v[0,1])*(v[1,0]+v[1,1])
V0=wedge(U)
for j,k in product((0,3),repeat=2):
    assert V0[:,j+4*k]==s.eye(16)[:,k+4*j]
W=wedge(rot)
assert W.T*W==s.eye(16)
for v in B:
    t=rot*v*rot.T
    assert t in B and (h(v),l(v))==(l(t),h(t))
    assert W*wedge(v)*W.T==wedge(t)
    for s1,s2 in product(B,repeat=2):
        assert rot*(s1*v*s2.T)*rot.T==(rot*s1*rot.T)*t*(rot*s2*rot.T).T
print('ordinary swap on even sheets, rotation normalizer in Fock space and all 512 link transformations')
# Verify the copying law on every simultaneous B-eigenvalue assignment.
def matrix(vals,g):return s.diag(*vals)*U**g
for b0,b1,k in product((-1,1),(-1,1),(0,1)):
    v=matrix([b0,b1],k)
    for side,i in product((0,1),repeat=2):
        a=[1,1];a[i]=-1
        signs=[b0,b1];signs[i^(k if side else 0)]*=-1
        assert matrix(signs,k)==(v*s.diag(*a) if side else s.diag(*a)*v)
        assert matrix([b0,b1] if side else [b1,b0],1-k)==(v*U if side else U*v)
# Flat sector count by signed holonomies. A lifted orbit has four sign colors.
def comp(a,b):
    # whether a connected cover is sign-trivial, via a common invariant vector
    if h(a)==h(b)==1:
        return 0 not in [int(a[j,j]!=1 or b[j,j]!=1) for j in range(2)]
    return (a-s.eye(2)).col_join(b-s.eye(2)).rank()==2
def key(a,b):
    return min(tuple(w*a*w.T)+tuple(w*b*w.T) for w in B)
pairs={(key(a,b),h(a),h(b)) for a,b in product(B,repeat=2) if a*b==b*a and comp(a,b)}
counts={k:sum((x,y)==k for _,x,y in pairs) for k in product((1,-1),repeat=2)}
assert len(pairs)==15 and sorted(counts.values())==[3,3,3,6]
assert {(h(a),l(a)) for a,b in product(B,repeat=2) if a*b==b*a and comp(a,b)}==set(product((1,-1),repeat=2))
print('copying and sign projections, distinct closed characters. Flat pair orbit counts',counts)

# Torus Wilson words on physical orbits. h=sheet exchange, l=row sign product.
def char(mat,j): return (1,h(mat),l(mat),h(mat)*l(mat))[j]
Hol=[(s.Matrix(2,2,u[:4]),s.Matrix(2,2,u[4:])) for u,_,_ in pairs]
T=s.Matrix(4,4,lambda i,j:sum(char(a,i)*char(b,j) for a,b in Hol))
print('two Wilson traces in order 1,h,l,hl',T)
from collections import Counter
print('simultaneous meridional grades',sorted(Counter((h(a),l(a)) for a,b in Hol).items()))
