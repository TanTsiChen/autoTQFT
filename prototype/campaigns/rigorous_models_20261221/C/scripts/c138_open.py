"""Rational inequalities for every open interval on an 18-mark circle."""
import budget
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from pathlib import Path
import json
den=10**7
u=6180340
assert u*u+den*u>den*den
@lru_cache(None)
def dyck(n):
    if not n:return [()]
    ans=[]
    for i in range(1,n,2):
        for a,b in product(dyck(i-1),dyck(n-i-1)):
            ans.append((i,)+tuple(1+j for j in a)+(0,)+tuple(i+1+j for j in b))
    return ans
def interval(r):
    d=dyck(r+1+(r+1)%2);ind={p:i for i,p in enumerate(d)}
    tab=[]
    for p in d:
        line=[]
        for i in range(r):
            j=i+1
            if p[i]==j:line.append((ind[p],den))
            else:
                a=list(p)
                a[i],a[j]=j,i
                a[p[i]],a[p[j]]=p[j],p[i]
                line.append((ind[tuple(a)],u))
        tab.append(line)
    def mul(h):return [sum(h[i]*w for i,w in row) for row in tab]
    h=[10**10]*len(d)
    if r:
        for _ in range(135):
            y=mul(h); v=max(y)//10**10+1;h=[t//v for t in y]
    assert min(h)>0
    z=max((t+x-1)//x for t,x in zip(mul(h),h))
    return z,h
out=[];cost=18*den-137879071
for r in range(18):
    z,h=interval(r)
    excess=cost*(r+1)-18*(r*den-z)
    print('terms, #words, upper/10^7, excess/180000000',r,len(h),z,excess)
    assert excess<=18*den//(4 if r==0 else 2)
    out.append([z,h])
Path('results/r10/c138_open.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
