"""A265. Physical pair manifest, local words in the symmetric K=4 block and face coefficients."""
import measure
measure.begin()
import json
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
from collections import defaultdict
from math import comb
import sympy as s

out = Path('results')
def save(stem, x):
    (out/('phys3_'+stem+'.json')).write_text(json.dumps(x, indent=1)+'\n')

# Make the difference from (5) explicit. The reader checks against a fresh geometry.
m = json.loads((out/'phys2_pairs.json').read_bytes())
m.update(card='A265', scales={'D':'1','t':'lambda','j':'lambda^2'})
for r in m['rows']:
    if r[2][-1]=='flip':
        assert r[1]=='t' and r[3][-1]=='flip'
        r[1]='j'
save('pairs',m)
print(m['card'],m['sites'],m['scales'],len(m['rows']),'rows')

def link_words(letters):
    poly=defaultdict(F)
    for a in letters:
        poly[a*4]+=F(1,8)
        poly[a+'W'+a]+=F(1,4)
        poly[a+a+'W']-=F(1,8)
        poly['W'+a+a]-=F(1,8)
    for a,b in permutations(letters,2):
        poly[a+a+b+b]+=F(1,8)
        poly[a+b+a+b]-=F(1,16)
        poly[a+b+b+a]-=F(1,16)
    return {k:str(v) for k,v in sorted(poly.items())}

# Exact overlaps at the three possible intermediate field sizes. Sum by energy.
u,v=s.sqrt(5),s.sqrt(17)
K=s.QQ.algebraic_field(u,v)
one=K.one
u,v=map(K.from_sympy,(u,v))
a=(one+9*one/(u*v))/2
d=(one+u/5)/2
def coeff(turn):
    n=8 if turn else 0
    c=K.zero
    for h in range(5):
        for k in range(13):
            sg=sum((-1)**i*comb(n,i)*comb(12-n,k-i) for i in range(k+1))
            c+=comb(4,h)*a**(4-h)*(one-a)**h *sg*d**(12-k)*(one-d)**k / (
                16*u-(4-2*h)*v-(12-2*k)*one)
    r=K.to_sympy(c/u)
    assert r.is_Rational and r>0
    return r
b0=coeff(False)
kappa=2*coeff(True)
record={'symbols':'a,b are distinct L_e, W denotes any one summand in W. Each unordered pair once.',
        'H2_per_link':{'aa':'-1/2'},'H2_direct':{'W':'1'},
        'H4_two_links_one_W':link_words('ab'),
        'H4_per_vertex':{'identity_over_sqrt5':str(-2*b0),'B_over_sqrt5':str(-kappa)}}
save('words',record)
print('H4 polynomial',record['H4_two_links_one_W'])
print('b0/sqrt(5)',b0)
print('kappa/sqrt(5)',kappa)
