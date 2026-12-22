"""Generate full Ising x Ising, in a positive-dimension unitary gauge."""
import measure
measure.begin()
from itertools import product
from fractions import Fraction
from pathlib import Path
import json
from autotqft.verification import category,scalar
labels='1fs'
def fuse(a,b):
    if a=='1':return b
    if b=='1':return a
    if a==b=='s':return '1f'
    return '1' if a==b else 's'
def recouple(a,b,c,d,e,h):
    if a==b==c=='s':return (-1 if e==h=='f' else 1,1)
    return (-1 if a+b+c+d in ('fsfs','sfsf') else 1,0)
def cross(a,b,c):
    return {'ff1':8,'sfs':-4,'fss':-4,'ss1':-1,'ssf':3}.get(a+b+c,0)
def literal(*terms):
    v=[Fraction() for _ in range(8)]
    for p,c in terms:v[p%8]+=(-1 if p%16>=8 else 1)*c
    while len(v)>1 and not v[-1]:v.pop()
    vals=[[a.numerator,a.denominator] for a in v]
    return dict(rat=vals[0]) if len(vals)==1 else dict(coordinates=vals)
def make(sign):
    def key(l,r):return '|'.join(a+b for a,b in zip(l,r))
    f={}; r={}
    for a,b in product(labels,repeat=2):
        for e in fuse(a,b):
            r[a+b+e]=cross(a,b,e)
            for c in labels:
                for d in fuse(e,c):
                    for h in fuse(b,c):
                        if d in fuse(a,h):f[a+b+c+d+e+h]=recouple(a,b,c,d,e,h)
    F={}; R={}; N=[]
    for x,y in product(f,repeat=2):
        a,k=f[x]; b,j=f[y]
        F[key(x,y)]=literal((0,Fraction(a*b,2**((j+k)//2)))) if j+k!=1 else literal((2,Fraction(a*b,2)),(6,Fraction(-a*b,2)))
    for x,y in product(r,repeat=2):
        t=key(x,y)
        R[t]=literal((sign*(r[x]+r[y]),1))
        N.append(t.split('|')+[1])
    spec=dict(schema='spec@v3',indexing='scalar@v1',ring='IsingSquared',cat=f'A237_{sign}',
              labels=[a+b for a,b in product(labels,repeat=2)],unit='11',
              multiplicity_free=True,unrecognised=[],N=N,F=F,R=R,
              coefficient_field=dict(coeffs=[1]+7*[0]+[1],root_index=8,root_order='real_imag_lex_exact@v1'))
    path=Path('results/phys_'+('plus' if sign==1 else 'minus')+'.spec.json')
    path.write_text(json.dumps(spec,separators=(',',':'))+'\n')
    print(path,'rank',len(spec['labels']),'NFR',len(N),len(F),len(R),flush=True)
    assert scalar.select_checked_data(spec) is not None
    result=category.verify(path.read_bytes(),braided=True)
    print(result.scope,result.outcome,result.runtime,flush=True)
    for stage in result.checks: print(stage,flush=True)
    assert result.scope=='NFR' and result.outcome=='PROVED'
for sign in (1,-1):make(sign)
