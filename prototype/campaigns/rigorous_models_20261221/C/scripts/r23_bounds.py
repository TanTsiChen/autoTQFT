"""Exact finite-volume comparison for occupied squares and vertices."""
import budget
from r23_scalar import *
from math import factorial
import json
from pathlib import Path

hi=R(1,5)
m=R(1,40)
out={}
def record(k,z):
    out[k]=z
    print(k,z)
def low(z):
    return (100000*z).__floor__()
def high(z):
    return (100000*z).__ceil__()
for k in ['W','G']:
    S,v=scalar(k,hi)
    rowmin=min(sum(S.row(i)) for i in range(S.rows))
    print(k,'scalar edges',len(links(k)),'minimum row',rowmin)
    assert rowmin>=R(2,5)
w,g=(moments(k,hi,m) for k in ['W','G'])
w0,g0=(moments(k,hi) for k in ['W','G'])
record('tilted',[high(i) for i in w+g])
record('ordinary',[high(i) for i in w0+g0])
ww=R(9,10)
for typ,a,b,weight in [('W',5,4,1),('G',4,5,ww)]:
    vals=[(a*w[i]+b*ww*g[i])/weight for i in range(3)]
    ratios=[vals[i]+vals[i+1] for i in range(2)]
    shift=a*w0[0]+b*g0[0]
    record('continuation '+typ,[high(y) for y in ratios])
    record('shift '+typ,high(shift))
    assert max(ratios)<1 and shift<R(5,8)

vac=1/((1+w0[1])**8*(1+g0[1])**6)
record('vacancy',low(vac))
assert vac>R(11,20)
# Repeat each single-state lower estimate in the two-excitation resolvent.
# c_s is scaled by x, c_d by x^2. Only the states used by the indicated
# electrical network are retained. Removing extra positive paths is allowed.
s=R(5,8)
d=2+s
b=4+s
y=1/d
z=d/(d*d-1)
f=1/(d*d-1)
L=Matrix([[b,-1,0],[-1,b,-1],[0,-1,b]])
qL,qF,qR=L.inv()*Matrix([2*y,f,y+z])
record('qW',[str(r) for r in (y,z,f,qL,qF,qR)])
# Reduce ac to empty via two arms, ef to empty via er, then the e and r arms
def series(*c):
    return 1/sum(1/u for u in c)
c_left=2*series(y/hi**2,y*qL)
c_right=series(y/hi**2,y*qR)+series(z/hi**2,z*qR)
cw=series(c_left,qL*qF,qF*qR,c_right)
# G. The z column has two contributions through x and y.
cg=series(y/hi**2,2*y**3,2*y**3,y/hi**2)
record('conductance',[low(i) for i in (cw,cg)])
print('exact',cw,cg)
assert cw>R(1,100) and cg>R(1,20)
gap=R(1,160)
var=gap*hi**4/m
record('variance',str(var))
assert var==R(1,2500)
assert R(11,20)*(1-var)>R(74,100)**2 and (R(74,100)-R(2,100))**2>R(1,2)
assert R(5,4)*R(1,2)*R(1,100)==gap
assert R(7,4)**2>3
assert gap*hi**4==R(1,100000)
record('gap endpoint',str(gap*hi**4))
Path('results/r23/scalar.json').write_text(json.dumps(out,indent=2,default=int)+'\n')
# No need to match the two different resonant bonds. Only conversion has
# an adjustable magnitude k. Factor out k on each link of the subnetwork.
for k in (R(0), R(1,2)):
    L[0,1]=L[1,0]=-k
    qL,qF,qR=L.inv()*Matrix([2*y,f,y+z])
    cl=2*series(y/hi**2,y*qL)
    cr=series(y/hi**2,y*qR)+series(z/hi**2,z*qR)
    slope=series(cl,qL*qF,qF*qR,cr)
    print('k lower endpoint',k,'slope after factoring k in every link',low(slope),slope)
    assert slope>(R(4,625) if k==0 else R(1,125))
S,v=scalar('W',hi)
qmax=dict(zip(W[1:],S.inv()*v))
caps=[qmax[k]/hi**2 for k in ('ac0','ef0','acr','efr')]
print('cast to x^2 upper bounds, 1e-5',*(high(i) for i in caps))
upper=6*(caps[0]*caps[1]+caps[2]*caps[3])
print('gap upper bound, 1e-5', high(upper))
assert upper<R(21,40)
