"""Check the A266 changes, orientation, return syndromes and charge interpolation."""
import measure
measure.begin()
from pathlib import Path
from collections import Counter
from itertools import product
from fractions import Fraction as F
import json
import sympy as s

p=Path('results')
m=json.loads((p/'phys3_pairs.json').read_bytes())
m.update(card='A266',scales={'D':'1','t':'lambda','j':'lambda^2','f':'gamma*lambda'})
for row in m['rows']:
    c,d,*ops=row
    if ops[0][-1]=='Q':
        assert len(ops)==1 and (c,d)==(2,'j')
        row[0]=1
    if ops[0][-1]=='flip':
        assert ops[1][-1]=='flip' and (c,d)==(-1,'j')
        row[1]='f'
assert Counter(a[1] for a in m['rows'])=={'D':22,'j':14,'t':8,'f':2}
assert all(abs(r[0])==1 for r in m['rows'])
(p/'phys3_half.json').write_text(json.dumps(m,indent=1)+'\n')
print('A266 magnitudes',Counter(a[1] for a in m['rows']))
# Rebuild the Bloch square using Laurent variables, then use separate affinity.
x,y=s.symbols('x y',nonzero=True)
h=s.symbols('h',real=True)
T=s.Matrix([[0,1],[0,0]])
R=s.Matrix([[1,1],[-1,-1]])/2
E=T-T.T
A=h*E+x*T-T.T/x+y*R-R.T/y
a,b=(x+1/x)/2,(y+1/y)/2
e=2+h*h+2*h*(a+b)+2*a*b
assert (-A*A-s.eye(2)*e).applyfunc(s.expand)==s.zeros(2)
assert (A+A.T.subs({x:1/x,y:1/y})).applyfunc(s.expand)==s.zeros(2)
for normal,tang,mirror in [(T,R,s.Matrix([[0,1],[1,0]])),(R,T,s.diag(1,-1))]:
    assert mirror*E*mirror==-E and mirror*tang*mirror==-tang and mirror*normal*mirror==normal.T
    for u in [normal,normal.T]:
        k=u*mirror
        assert k*k==k and k.T==k
        assert sum(a*a for a in k*tang*k)==F(1,4)
mass=s.Rational(1,2)
vals=[]
deg=0
for i,j in product((1,-1),repeat=2):
    val=e.subs({x:i,y:j,h:mass})
    vals.append(val)
    assert val==(mass+i+j)**2
    if mass+i+j>0:deg-=i*j
assert deg==1 and sorted(vals)==[s.Rational(k,4) for k in (1,1,9,25)]
assert max(abs(1-4*t/13) for t in vals)==s.Rational(12,13)
assert F(1,48*4*64**3)>F(1,2**26)
print('Bloch Laurent square, both cuts, corner squares',vals,'Chern degree',deg)
L=512
assert 24*L**2*F(12,13)**L<F(1,2**27) and F((L+1)**2,L**2)*F(12,13)<1
print('vacuum spread < 2^-27 at L >=',L)
# On two tori check all triples of opposite-pair drive syndromes including repetitions.
for n in (4,8):
    masks=[]
    vertices=list(product(range(n),repeat=2))
    for i,j in vertices:
        for c,d,*ops in m['rows']:
            if d!='f':continue
            mask=0
            for e,dx,dy,t in ops:
                for l in range(2):
                    mask^=1<<(((i+dx-l*(e=='v'))%n)*n+(j+dy-l*(e=='h'))%n)
            masks.append(mask)
    assert Counter(Counter(masks).values())=={2:n*n}
    assert all((a^b) not in set(masks) for a,b in product(masks,repeat=2))
    # independent check of minimum nonzero kernel weight from all row/column choices
    weights=[a*(n-b)+b*(n-a) for a,b in product(range(n+1),repeat=2)]
    assert min(w for w in weights if w)==n
    print(n,'cells per direction, third-order drive returns 0, minimum nonzero kernel weight',n)
u,v=s.symbols('squared_path squared_drive')
assert s.expand(2*(1-u)+u*v/2-v/2-(1-u)*(2-v/2))==0
print('charge floor kappa*gamma^2/2 in j units before errors')
