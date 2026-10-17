"""Independent Python audit of the complete Conway bound.

Uses mmgroup matrices for actual words and successive kernels of linear
maps on the current fixed space. This does not reuse the scanner's
transposed-equation elimination or its C++ Witt routine.
"""
import sys,json,time,random
from pathlib import Path
from functools import lru_cache
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import Xsp2_Co1,XLeech2
from gf2 import basis,span,combine,quadratic_data

def action(v,m):
    out=0
    while v:
        bit=v&-v;v^=bit;out^=m[bit.bit_length()-1]
    return out

def kernel_step(vectors,m):
    """Kernel of v -> v*m+v, with coefficients tracked during elimination."""
    piv={};out=[]
    for i,v in enumerate(vectors):
        image=action(v,m)^v; preimage=v
        while image:
            p=image.bit_length()-1
            if p in piv:
                w,u=piv[p];image^=w;preimage^=u
            else:
                piv[p]=(image,preimage);break
        if not image:out.append(preimage)
    return out

@lru_cache(maxsize=None)
def actual_matrix(sign,pn=-1):
    g=Xsp2_Co1('y',sign)
    if pn>=0:g*=Xsp2_Co1('p',pn)
    return tuple(map(int,g.as_compressed_Co1_bitmatrix()))

def main():
    start=time.monotonic()
    cases=json.loads((ROOT/'results/conway_scan_cases.json').read_text())
    identity=[1<<i for i in range(24)]
    hist=Counter();checked=0;wchecks=0;maximum=15
    for ci,c in enumerate(cases):
        ub=c['sign_U'];b=c['rank_B'];r=b+len(ub)
        fU=identity
        for a in ub:fU=kernel_step(fU,actual_matrix(a))
        coc=c['cocycle_basis'];values=[0]*b;previous=0
        for seq in range(1<<len(coc)):
            gray=seq^(seq>>1)
            if seq:
                k=(gray^previous).bit_length()-1;v=coc[k]
                values=[a^((v>>(11*i))&2047) for i,a in enumerate(values)]
            previous=gray
            fixed=fU
            for a,pn in zip(values,c['permutation_numbers']):
                fixed=kernel_step(fixed,actual_matrix(a,pn))
            bound=1+r+len(fixed)
            if bound>=16:
                wchecks+=1
                q=lambda v:(XLeech2(v)**2).ord>>24
                bound=1+r+quadratic_data(fixed,q)['max_singular_dimension']
            assert bound<=15,(ci,gray,bound)
            hist[bound]+=1;maximum=max(maximum,bound);checked+=1
        if (ci+1)%5000==0:
            print(f'{ci+1}/{len(cases)} cases; {checked} graphs; {time.monotonic()-start:.1f}s',flush=True)
    primary=json.loads((ROOT/'results/conway_scan.json').read_text())
    assert checked==primary['graphs_checked']==504301
    assert {str(k):v for k,v in hist.items()}==primary['bound_histogram']
    out=dict(complete=True,graphs_checked=checked,maximum_bound=maximum,
             witt_calculations=wchecks,bound_histogram=dict(sorted(hist.items())),
             independent_method='successive kernels with tracked preimages; actual mmgroup word matrices; Python quadratic_data',
             cached_actual_word_matrices=actual_matrix.cache_info().currsize,
             elapsed_seconds=time.monotonic()-start)
    (ROOT/'results/conway_scan_verified.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
