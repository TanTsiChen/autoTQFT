"""Certify Loewner inequalities on the 8-dimensional digon image by exact congruence."""
import measure
measure.begin()
from flint import fmpq
from r3_eliminate import t,p,words,rows,inv,bad
from fractions import Fraction as Q
from math import ceil
from pathlib import Path
import json
# Positive root in (0,1). Bound signs with exact rational intervals.
lo,hi=fmpq(0),fmpq(1)
for _ in range(96):
    mid=(lo+hi)/2
    if mid**4+mid**2<1:lo=mid
    else:hi=mid
def positive(x):
    l=sum(min(x[i]*lo**i,x[i]*hi**i) for i in range(4))
    h=sum(max(x[i]*lo**i,x[i]*hi**i) for i in range(4))
    assert l>0 or h<0
    return l>0
def psd(M):
    for j in range(len(M)):
        d=M[j][j]
        if not d:
            if any(M[j][j:]):return False
        elif not positive(d):return False
        else:
            for i in range(j+1,len(M)):
                if M[i][j]:
                    v=M[i][j]*inv(d)%p
                    for k in range(j+1,len(M)):
                        M[i][k]=(M[i][k]-v*M[j][k])%p
    return True
def gram(vec):
    return [[sum((v[i]*v[j] for v in vec),0)%p for j in range(8)] for i in range(8)]
def test():
    out=[]
    for phase in range(2):
        forms=[]
        for a in words:
            cols=rows(a,True)
            def forbidden(y):
                return any(bad(a,y,j) for j in (1,3,5)) or (phase and any(
                    bad(a,y,j) and (a[j],y[j],y[j-1])[(2-j//2)%3]==0 for j in (0,2,4)))
            B=gram([r for y,r in cols.items() if forbidden(y)])
            A=gram([r for y,r in cols.items() if (bad(a,y,2) if phase else
                    (bad(a,y,0) and not y[-1])) and not forbidden(y)])
            forms.append((A,B))
        for k in [1,2,3,4,5,6,7,8,9,10,12,16,24,32,64,128]:
            if all(psd([[k*b-a for a,b in zip(u,v)] for u,v in zip(A,B)]) for A,B in forms):
                print('stage',phase+1,'64 exact V*(kB-A) V PSD, with A excluding B, k =',k)
                out.append(k)
                break
    assert len(out)==2
    return out
k1,k2=test()
# A\B and B orthogonal, stacked pair norm <= sqrt(1+k)
# c=1+2k covers A\B. Add one for the part in B.
c1=4*(2+2*k1)
c2=(4+3*c1)*(2+2*k2)
a43=4+3*c2
print('improved comparison',c1,c2,a43)
def bounds(m,a,h=729):
    z=Q(1,h)
    rho=Q(1,9)+Q(1,81)+Q(1,729)+(m-4)*z
    delta=rho+2*(rho+(rho-Q(1,9))+(m-4)*z)
    assert delta<1 and rho<1
    # all test terms at each location commute; block constants via going via roots
    # separately for retreat and advance. In A23 select product failure at each of three
    # positions. A43 has two positions. Direct sum of failures B_i.
    checks=3 if a==7 else 2
    retreat=7*m*m*(1+rho)**6
    ascent=(m+1)*(1+rho)**7/z
    # bound sum_i S_i' by K and Y
    C=2*checks*(7*retreat+ascent)
    gap=min((1-delta)/(2*m*m),1/(2*a*C))
    print('M',m,'weights',z,'rho',rho,'delta',delta,'gap denominator',ceil(1/gap))
    return dict(M=m,a=a,rho=rho,delta=delta,w2=z,C=C,gap=gap,den=ceil(1/gap))
data=[bounds(m,a,h) for m,a in ((63,7),(57,a43),(60,a43),(63,a43)) for h in (6561,729)]
Path('results/r3_sharp.json').write_text(json.dumps(data,indent=2,default=str)+'\n')
