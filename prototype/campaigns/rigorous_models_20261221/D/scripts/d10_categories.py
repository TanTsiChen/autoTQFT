"""Verify the generating factors and tie the full nine-particle table to them exactly."""
import budget,json,hashlib
from pathlib import Path
from itertools import product
from fractions import Fraction as Q
from autotqft.verification import category
from collections import Counter

source=Path('../A/results/phys_plus.spec.json')
r=json.loads(source.read_bytes())
out=Path('results/r10')
expected={'ff1':8,'ssf':3,'ss1':-1,'sfs':-4,'fss':-4}
def z(e):
    return [Q((-1)**(e//8) if i==e%8 else 0) for i in range(8)]
def literal(a):
    u=([a['rat']] if 'rat' in a else a['coordinates'])
    return [Q(*j) for j in u]+[Q(0)]*(8-len(u))
def mul(a,b):
    return [sum(u*v*z(i+j)[k] for i,u in enumerate(a) for j,v in enumerate(b) if u and v) for k in range(8)]
def single(x):
    a,b,c,d,l,h=x
    if a==b==c=='s':
        return [(u-v)*(-1 if l==h=='f' else 1)/2 for u,v in zip(z(2),z(6))]
    return z(8 if x[:4] in ('sfsf','fsfs') else 0)
def valid(a,b,c):
    if a=='s' or b=='s':
        return c in ('1f' if a==b else 's')
    return c==('1' if a==b else 'f')
assert r['coefficient_field']=={'coeffs':[1,0,0,0,0,0,0,0,1],'root_index':8,'root_order':'real_imag_lex_exact@v1'}
assert set(r['labels'])==set(map(''.join,product('1fs',repeat=2)))
assert r['unit']=='11'
assert set(tuple(v) for v in r['N'])=={(a,b,c,1) for a,b,c in product(r['labels'],repeat=3) if all(valid(*w) for w in zip(a,b,c))}
for k,v in r['F'].items():
    a,b=map(''.join,zip(*k.split('|')))
    assert literal(v)==mul(single(a),single(b))
for k,v in r['R'].items():
    a,b=map(''.join,zip(*k.split('|')))
    assert literal(v)==z(expected.get(a,0)+expected.get(b,0))
def toric():
    labels=['00','10','01','11']
    def add(x,y):return ''.join('0' if a==b else '1' for a,b in zip(x,y))
    N=[[a,b,add(a,b),1] for a,b in product(labels,repeat=2)]
    F={'|'.join([a,b,c,add(a,add(b,c)),add(a,b),add(b,c)]):dict(rat=[1,1]) for a,b,c in product(labels,repeat=3)}
    R={'|'.join([a,b,c]):dict(rat=[-1 if a[1]==b[0]=='1' else 1,1]) for a,b,c,_ in N}
    return {**r,'unit':'00','cat':'D168_TC','ring':'Z2xZ2','labels':labels,'N':N,'F':F,'R':R}
for name,entry in [('ising2',r),('toric',toric())]:
    raw=(json.dumps(entry,separators=(',',':'))+'\n').encode()
    if name=='ising2':assert raw==source.read_bytes()
    (out/(name+'.spec.json')).write_bytes(raw)
    print(name,hashlib.sha256(raw).hexdigest(),[len(entry[t]) for t in 'NFR'],flush=True)
    res=category.verify(raw,braided=True)
    assert res.outcome=='PROVED' and res.scope=='NFR'
    print(res.scope,res.outcome,res.checks,flush=True)
    rows=Counter((a,b) for a,b,c,m in entry['N'] if c==entry['unit'])
    assert len(rows)==len(entry['labels'])
    assert all(a==b for a,b in rows)
    vals=entry['R']
    # A row is transparent only if every double crossing on it is the identity.
    transparent=set(entry['labels'])
    for a,b,c,m in entry['N']:
        if mul(literal(vals['|'.join([a,b,c])]),literal(vals['|'.join([b,a,c])]))!=z(0):transparent.discard(a)
    assert transparent=={entry['unit']}
print('Both transparent subcategories trivial. D168 by Deligne product, no rank-36 verifier run.')
