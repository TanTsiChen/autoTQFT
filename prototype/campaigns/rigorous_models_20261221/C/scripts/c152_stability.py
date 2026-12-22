"""Exact local mask charges and tolerance arithmetic on C138."""
import budget,json
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
folder=Path('results/r10')
g=json.loads((folder/'c138_gap.json').read_text())
den=g['den']
gap=F(g['gap'],den)
e=18-F(g['disk_lower'],den)
assert gap==F(451,10000)
loss=[(r+1)*e/18-(r-F(z,den)) for r,(z,h) in enumerate(json.loads((folder/'c138_open.json').read_text()))]
assert len(loss)==18 and all(x<=F(47,200) if r==0 else x<=F(47,100) for r,x in enumerate(loss))
# tally every nonempty 18-cycle deletion mask with integer counts of runs
def cost(mask):
    out=Counter()
    j=0
    t=mask.bit_length()-1
    for i in range(t+17,t-1,-1):
        if mask>>(i%18)&1:out[j]+=1;j=0
        else:j+=1
    return out
upper=F(47,200)
# Compare in a common denominator
ds=18*den
ns=[int(x*ds) for x in loss]
assert all(F(y,ds)==x for x,y in zip(loss,ns))
for mask in range(1,1<<18):
    c=cost(mask);m=mask.bit_count();s=m-c[0]
    assert sum((r+1)*k for r,k in c.items())==18
    assert sum(ns[r]*k for r,k in c.items())*200<=47*(m+s)*ds
print('all nonempty masks',2**18-1,'largest isolated and nonempty losses',loss[0],max(loss[1:]))
# A face receives one count or one vertex charge, or 3/2 for a broken edge.
pieces=[(1,3),(1,1),(F(3,2),2)]
margin=min(charge-upper*(1+length) for charge,length in pieces)
assert margin==F(3,50)>gap
error=F(1,1000)
assert gap-36*error==F(91,10000) and margin-36*error>gap-36*error
print('guard margin',margin,'subset gap',gap,'allowed interval error',error,'remaining gap',gap-36*error)
