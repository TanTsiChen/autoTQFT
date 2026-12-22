"""Physical spin reflection, swap syndromes and finite-coupling link identities for A252."""
import measure
measure.begin()
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import sympy as s

raw=json.loads(Path('results/phys2_pairs.json').read_bytes())
coeff=json.loads(Path('results/phys2_coeff.json').read_bytes())
I=s.eye(2)
X=s.Matrix([[0,1],[1,0]])
Y=s.Matrix([[0,-s.I],[s.I,0]])
Z=s.diag(1,-1)
paulis=dict(zip('IXYZ',[I,X,Y,Z]))
tensor=s.kronecker_product
axes={a+b:tensor(M,N) for a,M in paulis.items() for b,N in paulis.items()}
P={k:sum((c*axes[u] for c,u in v['words']),s.zeros(4))/s.sqrt(v['norm2'])
   for k,v in raw['axes'].items()}
S=s.zeros(16)
for i,j in product(range(4),repeat=2):
    S[4*i+j,4*j+i]=1
assert sum((tensor(A,A) for A in axes.values()),s.zeros(16))==4*S
for mu,(U,reflect) in enumerate([(s.diag(1,-s.I,-1,-s.I),'2134'),
                                 (s.diag(1,s.I,1,s.I),'1243')]):
    assert U*U.conjugate()==U*U.H==s.eye(4)
    for a,b in zip('1234Q',reflect+'Q'):
        delta=(U*P[a].conjugate()*U.H-P[b]).applyfunc(s.expand)
        assert delta==s.zeros(4),(mu,a,b,delta)
    assert tensor(U,U)*S.conjugate()*tensor(U,U).H==S
    # Each seam contains one port from each sheet. Either matching is a permutation
    # of the reflected list of right components, hence preserves its Euclidean norm.
    for assignment in (I,X):
        assert assignment.T*assignment==I
print('physical antiunitaries on all axes, two seam matchings and global swap insertion OK')

# Local part of a lifted flux is i b_j b_k = i Gamma_j Gamma_k, up to sign.
G=[axes[key] for key in ('XI','YI','ZX','ZY')]
W=[s.I*G[j]*G[k] for j,k in [(0,2),(2,1),(1,3),(3,0)]]
assert all(C*C==s.eye(4) for C in W)
channels=Counter()
inside=s.zeros(16)
for key,A in axes.items():
    assert all(A*C==C*A or A*C==-C*A for C in W)
    m=sum(A*C!=C*A for C in W)
    channels[2*m]+=1
    if not m:
        inside+=tensor(A,A)
        assert key in ('II','ZZ')
assert channels[0]==2 and set(channels)=={0,4,8}
assert inside==s.eye(16)+tensor(P['Q'],P['Q'])
assert inside**2==2*inside
print('numbers of lifted negative faces created by the 16 Pauli channels',sorted(channels.items()))

# Constant coefficients on any L-grid with L>3. Verify weighted mass curvature.
x,y,m=s.symbols('x y m')
cx,cy=(x+1/x)/2,(y+1/y)/2
weight=2-cx**2-cy**2
def mean(f):
    h=f.expand()
    assert all(abs(term.as_powers_dict()[a])<=3 for term in s.Add.make_args(h) for a in (x,y))
    return h.coeff(x,0).coeff(y,0)
assert mean(weight)==1 and mean(weight*(weight+(m+cx+cy)**2))==2+m**2
assert s.simplify(s.diff(m/(2*s.sqrt(2+m**2)),m)-(2+m**2)**(-s.Rational(3,2)))==0
assert (1+F(1,12))/4==F(13,48)
a,b,c,d=[F(*t) for t in coeff['star']]
assert a==c==d==0 and b>0
lo,hi=F(10088833,10**10),F(10088834,10**10)
assert lo**2<5*b*b<hi**2
assert lo-F(1,2**30)>F(1,1000)
assert 61*hi/2<F(1,25)
assert F(13,48)-F(1,60)==F(61,240)>F(1,4)
print('reference gap > Jr/1000, 61 kappa/2 < 1/25, uniform K=2 charge cost >= 61 kappa j0 / 240')

# A reflected half gives a flat permutation connection with zero normal handle.
# Use independent formal bits for the gauge at every site plus two handle bits.
for L in (4,8):
    V=list(product(range(L),repeat=2))
    def step(v,d):
        return tuple((u+(i==d))%L for i,u in enumerate(v))
    def frame(v):return 1<<(L*v[0]+v[1])
    def edge(v,d):return frame(v)^frame(step(v,d))^((1<<(L*L+d)) if v[d]==L-1 else 0)
    def handle(d):return 1<<(L*L+d)
    for mu,h in product((0,1),range(L)):
        def in_half(v):return (v[mu]-h)%L<L//2
        def reflect(v):
            return tuple((2*h-1-u)%L if i==mu else u for i,u in enumerate(v))
        def copy_edge(v,d):
            w=step(v,d)
            if in_half(v)!=in_half(w):return 0
            if in_half(v):return edge(v,d)
            return edge(reflect(w if mu==d else v),d)
        for v in V:
            assert not (copy_edge(v,0)^copy_edge(v,1)^copy_edge(step(v,0),1)^copy_edge(step(v,1),0))
            for d in (0,1):
                u,hol=v,0
                for _ in range(L):
                    hol^=copy_edge(u,d)
                    u=step(u,d)
                assert hol==(0 if d==mu else handle(d))
print('formal gauge bits and both handles, all seams L=4,8, copied normal holonomy trivial')

# Regroup actual transition and direct terms on each link. Work in units D.
scales={name:s.Rational(*pq) for name,pq in raw['scales'].items()}
t,j=scales['t'],scales['j']
assert j==t**2==s.Rational(1,16)
r,l=s.symbols('s l',real=True)
R=I-Z-r*t*l*X+r**2*j*l**2*I/2
assert s.expand(R.det()-r**4*j**2*l**4/4)==0
assert R.trace()==2+r**2*j*l**2
assert s.simplify(R.subs({r:1,l:4}).trace()/2-s.Rational(3,2))==0
assert (s.Rational(3,2)-s.Rational(1,16))**2>2 and hi*F(1,16)<F(1,16)
seen=Counter()
for e,dx,dy,p,q in [('h',1,0,'1','2'),('v',0,1,'3','4')]:
    for z,A,B,C,D in product((1,-1),repeat=5):
        signs={(f'q{a}',0,0,p):i for a,i in enumerate([A,B])}
        for a,i in enumerate([C,D]):
            signs[f'q{a}',0,0,q]=signs[f'q{a}',dx,dy,q]=i
        signs[e,0,0,'xt']=1
        signs[e,0,0,'zxt']=z
        bare=Counter()
        for multiplier,scale,*factors in raw['rows']:
            if all(tuple(f) in signs for f in factors):
                bare[scale]+=multiplier*s.prod(signs[tuple(f)] for f in factors)
        value=A-B+z*(C-D)
        target=-2*((A*C+B*D) if z==1 else (A*D+B*C))
        assert bare['t']==-value and 2*bare['j']==2*target-4+value**2
        physical=-Z+r*t*bare['t']*X+r**2*j*bare['j']*I+(1-r**2)*j*target*I
        regrouped=R.subs(l,value)+(j*target-1-2*r**2*j)*I
        assert (physical-regrouped).applyfunc(s.expand)==s.zeros(2)
        seen[value]+=1
assert set(seen)=={-4,-2,0,2,4}
print('64 exact link regroupings on the entire path',sorted(seen.items()),'residual at |l|=4 > D/16')
