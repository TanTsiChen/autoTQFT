"""Test full-rank witnesses on the two-row strip for the three minimal triples at sum 6."""
from r9_ladder import *
def nondeg(x):
    return len([v for v in independent([x&7,(x>>3)&7,(x>>6)&7],3) if v])==3
L=[x for x in range(512) if nondeg(x)]
for m,v,h in [(4,1,1),(3,2,1),(2,2,2),(3,1,1),(2,2,1)]:
    best=[9,81,6561]
    for i in range(24):
        ks=[L[(13*i+31*k+5*k*k+3*i*k)%len(L)] for k in range(m+v+h)]
        M,V,H=ks[:m],ks[m:m+v],ks[m+v:]
        if len([a for a in independent(M,9) if a])<m:continue
        hist=strip(M,V,H,2)
        if hist<best:
            best=hist
            print((m,v,h),M,V,H,hist,flush=True)
            if not hist[-1]:break
print('2 by 3 witnesses')
for A,B,C in [([84,169],[285,428],[169,369]),([345,498],[244,460],[249,84])]:
    res=strip(A,B,C,3)
    print(A,B,C,res)
    if not res[-1]:break
