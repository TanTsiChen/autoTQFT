"""A252. Contract the odd face spins analytically and export field coordinates."""
import measure
measure.begin()
import json, math
from pathlib import Path
from itertools import product
from math import comb
from sympy import QQ,sqrt
from fractions import Fraction as F
K=QQ.algebraic_field(sqrt(5),sqrt(17))
U,V=[K.from_sympy(sqrt(n)) for n in [5,17]]
one=K.one
a=(one+9*one/(U*V))/2
b=(one+U/5)/2
def calc(turn):
    ans=K.zero
    for h in range(5):
        wh=comb(4,h)*a**(4-h)*(one-a)**h
        for k in range(13):
            sig=sum((-1)**m*comb(8 if turn else 0,m)*comb(4 if turn else 12,k-m)
                    for m in range(k+1))
            ans+=wh*sig*b**(12-k)*(one-b)**k/(16*U-(4-2*h)*V-(12-2*k)*one)
    return ans
def coords(y):
    # algebraic field generator sqrt(5)+sqrt(17)
    a,b,c,d=[F(str(t)) for t in ([0]*(4-len(y.to_list()))+y.to_list())]
    v=[22*b+d,56*a+c,32*a+c,2*b]
    assert sum(((K.one*r.numerator/r.denominator)*z for r,z in zip(v,[one,U,V,U*V])),K.zero)==y
    return v
def interval(v):
    lo=hi=F()
    d=10**60
    for x,n in zip(v,[1,5,17,85]):
        j=math.isqrt(n*d*d)
        lo+=x*F(j+(x<0),d)
        hi+=x*F(j+(x>0),d)
    return lo,hi
values={'odd_face':4*U-V-3*one,'return':calc(False),'star':2*calc(True)}
record={}
for name,y in values.items():
    v=coords(y)
    lo,hi=interval(v)
    n=lo*10**10//1
    assert 0<n and hi<(n+1)*F(1,10**10)
    print(name,'between',n,'and',n+1,'in 1e-10 units')
    print('coordinates in [1,sqrt5,sqrt17,sqrt85]',*[str(x) for x in v])
    record[name]=[[x.numerator,x.denominator] for x in v]
assert interval(coords(values['odd_face']))[0]>1
Path('results/phys2_coeff.json').write_text(json.dumps(record,indent=1)+'\n')
