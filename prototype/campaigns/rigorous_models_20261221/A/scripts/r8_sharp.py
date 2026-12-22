"""Stronger certificate on the same exported Hamiltonians. Rational operations only."""
from r8_gap import *
# Verify the stronger comparison directly. Global failures are simultaneous.
rate,leaf=F(21,200),F(1,9)
assert (proof:=compare(rate,leaf))
assert [sum(p>0 for p in row) for row in proof]==[3,3,15]
print('improved comparison pivots',rate,leaf)
for row0 in proof:print(' '.join(map(str,row0)))
for i in range(1,19):res[i]=1/(rate if i%3==0 else leaf)
c=pin(0,0);G=c/(1-beta)
d0,d1=[pin(x,1) for x in (main[0],main[-1])]
m=[5,9,5,3,3,6]
def influence(j):return tails[j%6]/tot
ringbeta=max((influence(j-1)*m[(j+1)%6]+influence(j+1)*m[(j-1)%6])/m[j] for j in range(6))
assert ringbeta<F(31,100)
ring=c/(1-F(31,100))
from math import lcm

S=lcm(tot.denominator,*(x.denominator for x in tails))
def local(k,trunc):
    a=(k+1)%6;b=(k-1)%6
    # incoming from prev holds its outgoing iff 1, therefore cap k+1.
    def pre(t):return int(S*(tot-(tails[t] if t<6 else 0)))
    x=pre(trunc);y=pre(min(a,trunc));z=pre(b)
    return min(x,z),max(0,x-z),min(y,z),max(0,y-z)
def step(x,y):
    a,b,c,d=x;u,v,w,r=y
    return (a*u+b*w,a*v+b*r,c*u+d*w,c*v+d*r)
def trace(x):return x[0]+x[-1]
def ratios(k,t,u):
    if k==6:
        yield trace(t),trace(u)
    else:
        for i in range(7):
            yield from ratios(k+1,step(t,local(k,i)),step(u,local(k,min(k,i))))
Amax=F(0);runs=0
for x,y in ratios(0,(1,0,0,1),(1,0,0,1)):
    assert 0<y<=x
    if x*Amax.denominator>y*Amax.numerator:Amax=F(x,y)
    runs+=1
assert runs==7**6 and Amax<F(2377,1000)
bound=ceil(max(G,Amax*(max(d0,d1)+ring)))
assert bound==97147
print('all fixed exteriors',runs,'h*1000 ceiling',ceil(1000*Amax))
print('ceilings of c,G,B,d0,d1',list(map(ceil,[c,G,ring,d0,d1])))
print('A148, unchanged Hamiltonians, gap >= J /',bound)
Path('results/r8_sharp.json').write_text(json.dumps(dict(rate=rate,leaf=leaf,c=c,G=G,ringbeta=ringbeta,ring=ring,
      h=Amax,d0=d0,d1=d1,denominator=bound),default=str,indent=1)+'\n')
