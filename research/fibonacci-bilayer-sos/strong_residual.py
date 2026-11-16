"""Replay a two-moment variational upper bound using commutators and scalar chiralities."""
from collections import Counter
import argparse
from fractions import Fraction as F
from itertools import product
import json
import math
from pathlib import Path
import numpy as np
from bilayer import ROOT,scalar
from certificate import save,sha
from full_layer_trial import orbit,integer_action,bare_layers
from rectangular_tori import remap,instance
from whole_layer_upper import product_quotient,transfer,relative


def ordered_tensor(d,q,corr):
    maps=[[(j%3+x)%3+3*((j//3+y)%4) for j in range(12)] for x,y in product(range(3),range(4))]
    basis=orbit(d)
    chir={}
    for i in range(12):
        for j in range(i+1,12):
            for k in range(j+1,12):
                key=(i,j,k)
                if key in chir: continue
                signed=Counter()
                for mp in maps: signed.update(remap({key:F(1)},mp))
                # Stabilizers can reverse a triple. In that case its
                # translation-invariant expectation vanishes.
                sub={q:v/12 for q,v in signed.items() if v}
                val=F(0)
                if sub:
                    parts,den,w=integer_action(d,sub,basis,(0,0))
                    val,_=product_quotient(parts,den,w,q)
                for mp in maps:
                    tri,sgn=scalar(tuple(mp[t] for t in key))
                    if tri in chir and chir[tri]!=val*sgn:
                        raise ValueError('incompatible chirality under translation')
                    chir[tri]=val*sgn
    # Use two rational quadratures for ordered repeated-site chiralities.
    tt={}
    for i,j,k in product(range(12),repeat=3):
        if i==j: tt[i,j,k]=(F(0),corr[relative(i,k)])
        elif j==k: tt[i,j,k]=(F(0),corr[relative(i,j)])
        elif i==k: tt[i,j,k]=(F(0),-corr[relative(i,j)])
        else:
            key,s=scalar((i,j,k));tt[i,j,k]=(s*chir[key],F(0))
    common=math.lcm(*(x.denominator for pair in tt.values() for x in pair))
    re=np.empty((12,12,12),dtype=object);im=np.empty_like(re)
    for k,(a,b) in tt.items(): re[k]=int(a*common);im[k]=int(b*common)
    return re,im,common


def cubic_trace(folder,source,build):
    """Only the invariant rank-three spin tensor survives the local SU(2) twirl.

    For ordered distinct sites its Cartesian tensor is epsilon times the
    scalar chirality divided by six. Repeated indices are treated via the
    exact spin commutator. A product of the two tensors gives a factor 1/6.
    """
    base=json.loads((source/'receipt.json').read_bytes())
    if json.loads((source/'model.json').read_bytes())!=instance(3) or base['conditions']!=sha(ROOT/'input/physical_conditions.json'):
        raise ValueError('model binding mismatch')
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    if sha(folder/'model.json')!=base['model']:
        raise ValueError('different physical instance')
    c=transfer()
    traces=[]
    for name,d in (('A',4),('B',2)):
        q=np.load(source/f'{name}.npy',allow_pickle=False)
        cert=json.loads((source/'witness.json').read_bytes())
        if sha(source/f'{name}.npy')!=cert[name]:
            raise ValueError('invalid source ket')
        corr=list(map(F,base['layers'][name]['correlations']))
        traces.append(ordered_tensor(d,q,corr))
        print(f'{name} ordered three-spin tensor complete',flush=True)
    # Multiply the three translation transfer matrices with integral numerators.
    ci=np.array([[int(z*16) for z in row] for row in c],dtype=object)
    ar,ai,da=traces[0];br,bi,db=traces[1]
    def convolve(x):
        for _ in range(3):
            x=np.tensordot(ci,x,axes=(1,0)).transpose(1,2,0)
        return x
    cr,si=convolve(br),convolve(bi)
    re=int((ar*cr-ai*si).sum());im=int((ar*si+ai*cr).sum())
    if im: raise ValueError('nonreal exact cubic energy')
    triple=F(re,6*16**3*da*db)
    v2=F(base['v_squared']);e=F(base['product']);r=F(base['product_residual_upper'])
    if abs(triple)>15*v2: raise ValueError('cubic moment violates its spectral cap')
    root=F(math.isqrt((v2.numerator<<120)//v2.denominator)+1,1<<60)
    cap=e+(F(base['half_double_commutator'])+15*root*r+triple)/v2
    guess=-2/(float(cap-e)+math.sqrt(float(cap-e)**2+4*float(v2)))
    a=F(guess).limit_denominator(10**9)
    upper=(e+2*a*v2+a*a*v2*cap)/(1+a*a*v2)
    receipt=dict(model=sha(folder/'model.json'),conditions=base['conditions'],seed_receipt=sha(source/'receipt.json'),
                 scope='global-ground-energy',shape=[3,4],units='total/J_ref',v_cubed=str(triple),
                 second_upper=str(cap),coefficient=str(a),upper=str(upper))
    if build: save(folder/'construction.json',receipt)
    else:
        if receipt!=json.loads((folder/'construction.json').read_bytes()): raise ValueError('cubic replay mismatch')
        save(folder/'receipt.json',receipt)
    print('cubic moment',float(triple),'second upper',float(cap),'coupled upper',float(upper),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
    a=p.parse_args();cubic_trace(a.folder,a.source,a.mode=='build')
