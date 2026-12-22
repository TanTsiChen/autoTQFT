"""Independent magnetic gauge with vertical phases over Gaussian integers. Every root of each period."""
import budget, json
from pathlib import Path
from fractions import Fraction as F
from itertools import product
src=json.loads(Path('results/r11/prices.json').read_text())
k=src['K']
assert k==48 and set(map(int,src['rows']))==set(range(5,12))
def check_walk(x0,y0,j,r):
    # matrix action by a gather stencil in transposed geometry; pairs are real and imaginary parts
    def spin(z,n):
        a,b=z
        return ((a,b),(-b,a),(-a,-b),(b,-a))[n%4]
    def phase(x,y):
        if x%4 not in (1,2) or y%2:return 0
        return r if y%4==0 else -r
    totals=[0]*(k+1)
    for init in (0,1):
        v={(x0,y0):(1-init,0,init,0)}
        for t in range(k+1):
            totals[t]+=sum(a*a+b*b+c*c+d*d for a,b,c,d in v.values())
            if t==k:break
            c0=(0,0,0,0)
            w={}
            radius=(t+2)//2
            for x in range(x0-radius,x0+radius+1):
                for y in range(y0-radius,y0+radius+1):
                    a,b,c,d=v.get((x,y),c0)
                    p,q,_,_=v.get((x-1,y),c0)
                    _,_,u,h=v.get((x+1,y),c0)
                    z=v.get((x,y+1),c0)
                    l,m=spin((z[0]+z[2],z[1]+z[3]),phase(x,y))
                    z=v.get((x,y-1),c0)
                    i,o=spin((z[2]-z[0],z[3]-z[1]),-phase(x,y-1))
                    row=(j*c+8*u+4*(l+i),j*d+8*h+4*(m+o),-j*a-8*p+4*(i-l),-j*b-8*q+4*(o-m))
                    if any(row):w[x,y]=row
            v=w
    return [F(b,2) for b in totals]
def interval(m,j):
    seq=[u/(16+j)**(2*t) for t,u in enumerate(m)]
    tail=upper=F(1)
    for t in range(1,k+1):
        seq=[u-v for u,v in zip(seq,seq[1:])]
        weight=tail/(2*t)
        upper-=weight*seq[0]
        tail-=weight
    return (upper-tail*seq[0])*F(16+j,8),upper*F(16+j,8)
cert={}
for j in range(5,12):
    row=src['rows'][str(j)]
    values=[]
    for r in range(3):
        m=list(map(F,row['moments'][r]))
        side=(1,4,4)[r]
        for x,y in product(range(side),range((1,4,2)[r])):
            assert check_walk(x,y,j,r)==m,(x,y,j,r)
        values.append(interval(m,j))
    prices=[values[0][0]-v[1] for v in values[1:]]
    assert prices==list(map(F,row['prices']))
    cert[j]=prices
    print('verified flat, all 16 quarter-turn and 8 half-turn roots, mass',F(j,8),
          'ppm', [x*10**6//1 for x in prices],flush=True)
# Flat comparison can be done channel by channel. Quarter rotations occupy two channels.
for j in range(5,12):
    rule=lambda v:min(2*v[0],v[1])
    print('price floor ppm',j, rule(cert[j])*10**6//1)
    if j<11:
        error=F(1,8)**2/(8*min(F(j,8),2-F(j+1,8)))
        print('interval ppm',j, min(rule([t-error for t in cert[s]]) for s in (j,j+1))*10**6//1)
for q,b in [(F(11,16),F(1,2000)),(F(1,2),F(1,10**9))]:
    assert 32*52**2*q**52 < b and 53**2*q<52**2
    print('width below',b,'for L >= 52, q',q)
# On subinterval t in [0,1] subtract t(1-t)/(2*64*min gap).
# Prove the quadratic is strictly positive directly by checking endpoints or discriminant.
for j in range(5,11):
    for h,factor in enumerate([2,1]):
        a=factor*F(1,128)/min(F(j,8),2-F(j+1,8))
        b=factor*(cert[j+1][h]-cert[j][h])-a
        c=factor*cert[j][h]-F(7,250)
        assert min(c,a+b+c)>0
        if -2*a<b<0:assert b*b<4*a*c
assert min(2*cert[8][0],cert[8][1])>=F(41667,10**6)
assert 2*F(41667,10**6)-F(1,10**9)>F(1,12)
assert 2*F(7,250)-F(1,2000)==F(111,2000)
print('Full quadratic interpolation gives 7/250 per weight, gap > 111/2000. Unit mass gives gap > 1/12.')
