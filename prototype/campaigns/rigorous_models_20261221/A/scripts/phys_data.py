"""Read both emitted tables afresh. Test the printed gauge, unitarity, twists,
dimensions, monodromy and modular identities in Q[z]/(z^8+1)."""
from flint import fmpq_poly as P,fmpq
from itertools import product
from collections import Counter,defaultdict
import json
from pathlib import Path
import measure
measure.begin()
one=P([1]); z=P([0,1]); mod=z**8+one
def root(n):return z**(n%16)%mod
def coord(t):
    if 'rat' in t:return P([fmpq(*t['rat'])])
    return P([fmpq(*v) for v in t['coordinates']])%mod
sq2=root(2)+root(-2)
assert sq2*sq2%mod==2

def check(hand):
    spec=json.loads(Path('results/phys_'+('plus' if hand==1 else 'minus')+'.spec.json').read_bytes())
    assert spec['coefficient_field']=={'coeffs':[1]+[0]*7+[1],'root_index':8,'root_order':'real_imag_lex_exact@v1'}
    labs=spec['labels']
    assert set(labs)=={a+b for a,b in product('1fs',repeat=2)} and spec['unit']=='11'
    N=defaultdict(set)
    for a,b,c,n in spec['N']:
        assert n==1 and c not in N[a,b]
        N[a,b].add(c)
    def table(t):return {tuple(k.split('|')):coord(v) for k,v in spec[t].items()}
    F=table('F'); R=table('R')
    assert len(F)==1296 and len(R)==len(spec['N'])==100
    d={a:sq2**a.count('s')%mod for a in labs}
    assert sum((v**2 for v in d.values()),P([]))%mod==16
    assert Counter(a.count('s') for a in labs)=={0:4,1:4,2:1}
    theta={a:root(a.count('f')*8+hand*a.count('s')) for a in labs}
    S={}
    for a,b in product(labs,repeat=2):
        def ok(t):return t.count('s')==2 or ('s' not in t and t.count('f')%2==0)
        assert N[a,b]=={c for c in labs if all(ok(t) for t in zip(a,b,c))}
        assert sum((d[c] for c in N[a,b]),P([]))%mod==d[a]*d[b]%mod
        for c in N[a,b]:
            exp=0
            for i,j,k in zip(a,b,c):
                if i==j=='s':exp+=hand*(3 if k=='f' else -1)
                elif i==j=='f':exp+=8
                elif {i,j}=={'s','f'}:exp-=4*hand
            assert R[a,b,c]==root(exp)
            assert R[a,b,c]*R[b,a,c]*theta[a]*theta[b]%mod==theta[c]
        S[a,b]=sum((R[a,b,c]*R[b,a,c]*d[c] for c in N[a,b]),P([]))%mod/4
        assert S[a,b].degree()<=7
    assert N['ss','ss']=={'11','1f','f1','ff'}
    assert sum((theta[a]*d[a]**2 for a in labs),P([]))%mod==4*root(2*hand)
    for a,b in product(labs,repeat=2):
        assert sum((S[a,c]*S[c,b] for c in labs),P([]))%mod==int(a==b)
        assert sum((R[a,a,c]*d[c] for c in N[a,a]),P([]))%mod==d[a]*theta[a]%mod
    blocks=defaultdict(dict)
    for (a,b,c,h,p,q),entry in F.items():
        assert p in N[a,b] and h in N[p,c] and q in N[b,c] and h in N[a,q]
        expected=one
        for t in zip(a,b,c,h,p,q):
            w=''.join(t[:4])
            if w=='ssss':expected=expected*sq2*(-1 if t[4]==t[5]=='f' else 1)/2
            if w in ('fsfs','sfsf'):expected=-expected
        assert expected%mod==entry
        blocks[a,b,c,h][p,q]=entry
    for (a,b,c,h),f in blocks.items():
        left={p for p in N[a,b] if h in N[p,c]}
        right={q for q in N[b,c] if h in N[a,q]}
        assert set(f)==set(product(left,right))
        for i,j in product(left,repeat=2):
            assert sum((f[i,k]*f[j,k] for k in right),P([]))%mod==int(i==j)
    print('nu',hand,'unitary F blocks',len(blocks),'R',len(R),'S squared=1, balanced twists, Gauss phase z^',2*hand,'global FPdim 16')
for hand in (1,-1):check(hand)

