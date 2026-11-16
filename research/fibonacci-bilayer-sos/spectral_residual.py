"""Exact spectral-inclusion intervals from integral complete-system trial kets."""
from pathlib import Path
from fractions import Fraction as F
from math import lcm
import argparse,json,time
import numpy as np
from bilayer import MODEL_SHA,ROOT
from tangent_certificate import Space,digest,root_up,isum

def action_row_cap(s):
    den=lcm(1,*(4*z.denominator for z in s.hcross.values()),*(v[1].scale for v in s.layers))
    bound=sum(max(int(np.max(np.asarray((abs(a.kr)+abs(a.ki)).sum(axis=1))))*(den//a.scale) for a in v.values()) for v in s.layers)
    return bound+sum(abs(int(den*q/4))*19 for q in s.hcross.values())
def metric_norm_squared(metric,values):
    # Both operands can have more than 40 significant bits after H acts.
    # Split before squaring. Each limb dot is summed by checked chunks.
    base=1<<18
    total=0
    for d in np.unique(metric):
        a=values[metric==d].ravel();limbs=[]
        while np.any(a):
            b=a%base
            a=(a-b)//base
            if np.any(a<0):
                # Signed quotient with a finite representation for negatives.
                neg=(a<0)&(b!=0);b[neg]-=base;a[neg]+=1
            limbs.append(b)
        for i,x in enumerate(limbs):
            for j in range(i+1):
                total+=int(d)*(1 if i==j else 2)*base**(i+j)*isum(x*limbs[j])
    return total

def verify(folder):
    start=time.monotonic();s=Space();out=[];cap=action_row_cap(s)
    for j in range(2):
        file=folder/f'trial-{j}.npy';q=np.load(file,allow_pickle=False)
        if q.shape!=(s.size,2) or q.dtype!=np.int32 or cap*max(abs(int(q.min())),abs(int(q.max())))>=2**61:raise ValueError('invalid integer witness')
        h,den=s.action(q,s.hcross,True)
        nn,ni=s.inner(q,q);e,im=s.inner(q,h);second=metric_norm_squared(s.metric,h)
        if not nn or ni or im:raise ValueError('invalid real expectation')
        en=F(e,den*nn);variance=F(second,den**2*nn)-en**2
        res=root_up(variance)
        out.append(dict(ket=digest(file),energy=str(en),variance=str(variance),residual_upper=str(res),interval=[str(en-res),str(en+res)]))
        print(j,'energy',float(en),'residual',float(res),'interval',float(en-res),float(en+res),'seconds',time.monotonic()-start,flush=True)
    result=dict(model=MODEL_SHA,conditions=digest(ROOT/'input/physical_conditions.json'),scope='full finite Hamiltonian, central integer magnetic weight',trials=out)
    file=folder/'spectral-intervals.json'
    if file.exists() and json.loads(file.read_bytes())!=result:raise ValueError('integer spectral replay differs')
    if not file.exists():file.write_text(json.dumps(result,indent=2)+'\n')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);verify(p.parse_args().folder)
