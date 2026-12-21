"""Finite rational arithmetic for both lower bounds and the star inequality."""
import measure
measure.begin()
from fractions import Fraction as Q
from math import ceil
from pathlib import Path
import json
def gap(m,a,ell):
    weights=[Q(1,9)**min(i,4) for i in range(m)]
    rho=sum(weights[1:])
    d=rho+2*sum(sum(weights[j:]) for j in [1,2,4])
    assert d<1 and 6*rho<1
    # Heat bath, using the previous common comparison for A21/A23.
    gamma=(1-6*rho)/m**2
    p=weights[-1]/(1+rho)**7
    hb=min(gamma/2,p*gamma/(6*ell*7*max(16,a)))
    # Star inequality and paths. Every block path has <=7M deletions,
    # at most M insertions. A loop can be compared with <=18M+1 steps.
    k=(1-d)/m**2
    c=(18*m+1)*4*ell*(1+rho)**7/weights[-1]
    path=min(k/2,1/(14*c*a))
    assert path>hb
    return dict(M=m,rho=rho,d=d,coefficient=a,L=ell,gamma=gamma,p=p,
                heat=hb,heat_den=ceil(1/hb),star=k,C=c,route=path,route_den=ceil(1/path))
# For a violation detected by a row with sum of coefficient norms <= 6,
# 64 output rows, split the tested vector into R and 1-R components.
b=2+4*64*6**2
# Each pass costs b*(1+3 previous) locally in the maximum or globally in sum.
# Pass 1 prior = odd vertex. Pass 2 prior = odd plus first-pass failures.
first=b*4
second=b*(1+3+3*first)
a=1+3+3*second
out={'A23':gap(63,7,10),'A21':gap(45,16,10),'A43':gap(57,a,9)}
assert out['A23']['heat_den']==2138964463195 and out['A21']['heat_den']==990245773958
for name,val in out.items():
    print(name,'comparison',val['coefficient'],'M',val['M'],'heat 1/',val['heat_den'],'route 1/',val['route_den'])
Path('results/r3_bound.json').write_text(json.dumps(out,default=str,indent=2)+'\n')
