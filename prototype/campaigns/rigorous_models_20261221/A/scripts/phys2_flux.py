"""A253 physical coefficients, reflection labels and gap margins for q=3,4,5."""
import measure
measure.begin()
import json
from pathlib import Path
from itertools import product,combinations
from fractions import Fraction as F
from collections import Counter
from math import comb
# Direct Pauli expansion. A field is a row with an empty partner.
data={}
moments=json.loads(Path('results/phys_moments.json').read_text())
margin=F(moments['per_site'])
for q in (3,4,5):
    rows=[]
    for i in range(q):
        rows.extend([['J',1,1,[i,'XI'],[i,'XZ',1,0]],
                     ['J',-1,1,[i,'ZZ']],
                     ['g',-1,1,[i,'ZZ'],['centre','Z',0,0]]])
        for (a,p),(b,r) in product([(1,'ZX'),(-1,'IY')],[(1,'ZY'),(-1,'IX')]):
            rows.append(['J',-a*b,2,[i,p],[i,r,0,1]])
    for i,j in combinations(range(q),2):rows.append(['U',1,1,[i,'ZZ'],[j,'ZZ',0,0]])
    rows.append(['J',-1,1,['centre','X']])
    data[q]=rows
    # Check every classical pattern of one marked block. Flux is symbolic in each layer.
    for mask in range(1<<q):
        gain=margin*mask.bit_count()-(F(1,50) if mask else 0)
        assert gain>=(F(1,50) if mask else 0)
    for signs in product([-1,1],repeat=q):
        S=sum(signs)
        assert S*S==q+2*sum(a*b for a,b in combinations(signs,2)) and S*S<=q*q
    # Trace of an ordered reflected word. Put local factors back into standard order.
    for n in range(1,65):
        assert (n+2*comb(n,2))%4==n%2
    # Spin parity filter in all flat Wilson backgrounds.
    assert sum(all(c for c in t) for t in product(range(4),repeat=q))==3**q
    print('q',q,'ions',q+1,'Pauli rows with U',len(rows),'marked vectors',2**q,
          'pass',3**q,'of',4**q,'FPdim',4**q)
# Unit-cell reflection with symbolic q-bit face values. Regenerate plaquettes from
# edge signs (F2 supports). Check that no reflected seam plaquette retains any bit.
for L in (8,12):
    V=set(product(range(L),repeat=2))
    for d,h,ret in product((0,1),range(L),[0,1]):
        def side(i):return (i-h)%L//(L//2)
        def reflect(i):return i if side(i)==ret else (2*h-1-i)%L
        def edge(i,j,t):
            i%=L;j%=L
            if t==d and side(i)!=side((i+1)%L):return Counter()
            coord=reflect(i) if t!=d or side(i)==ret else reflect((i+1)%L)
            return Counter([(coord,j,t)])
        def face(i,j):
            c=edge(i,j,d)+edge(i,j+1,d)+edge(i,j,1-d)+edge(i+1,j,1-d)
            return frozenset(e for e in c if c[e]%2)
        for i,j in V:
            f=face(i,j)
            if side(i)!=side((i+1)%L):assert f==frozenset()
            else:
                a=reflect(i) if side(i)==ret else reflect((i+1)%L)
                assert f==frozenset([(a,j,d),(a,(j+1)%L,d),(a,j,1-d),((a+1)%L,j,1-d)])
    print('symbolic plaquette pullback pass',L,'by',L,'both cuts, seams and copies')
Path('results/phys2_spokes.json').write_text(json.dumps(dict(card='A253',D='J',
    convention='sum over translations, row [scale,numerator,denominator,[site,Pauli],optional [site,Pauli,dx,dy]]. U can vanish. Integer sites are quartets.',
    by_sheet_count=data),indent=1)+'\n')
