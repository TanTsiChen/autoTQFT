"""Independent walks in a vertical gauge, all roots, plus rational interval tests."""
import budget, json
from math import comb
from fractions import Fraction as Q
from pathlib import Path
data=json.loads(Path('results/r10/moments.json').read_text())
K=data['K']
assert K==48 and set(map(int,data['rows']))==set(range(5,12))
def walk(r,s,n,bad):
    # Powers of 8A, both initial directions together. No hopping across a box boundary.
    out=[0]*(K+1)
    for column in range(2):
        now={(r,s):(1-column,column)}
        for j in range(K+1):
            out[j]+=sum(p*p+q*q for p,q in now.values())
            # A repeated forward step has coefficient T_i^2=0. Consequently
            # (-K^2)^j cannot wind in fewer than L powers, even at marked signs.
            assert all(max(abs(x-r),abs(y-s)) <= (j+1)//2
                       for (x,y),v in now.items() if any(v))
            if j==K:break
            new={}
            for (x,y),(p,q) in now.items():
                if not (p or q):continue
                a=-4 if bad and x%4 in (1,2) else 4
                u=(p+q)*(4 if y%2==0 else a)
                v=(q-p)*(a if y%2==0 else 4)
                for t,c,d in [((x,y),n*q,-n*p),((x-1,y),8*q,0),((x+1,y),0,-8*p),
                              ((x,y-1),u,-u),((x,y+1),v,v)]:
                    l,h=new.get(t,(0,0))
                    new[t]=(l+c,h+d)
            now=new
    return [Q(k,2) for k in out]
def polynomial(n,row):
    # Apply the polynomial via iterated forward differences on the moment functional.
    a=[t/((16+n)**(2*j)) for j,t in enumerate(row)]
    value=rest=Q(1)
    for j in range(1,K+1):
        a=[x-y for x,y in zip(a,a[1:])]
        w=rest/Q(2*j)
        rest-=w
        value-=w*a[0]
    return Q(n+16,8)*value,Q(n+16,8)*rest*a[0]
bounds={}
for n in range(5,12):
    saved=data['rows'][str(n)]
    flat=walk(0,0,n,False)
    assert flat==saved['flat']
    marked=list(map(Q,saved['marked']))
    for x in range(4):
        for y in range(2):assert walk(x,y,n,True)==marked
    a,t=polynomial(n,flat)
    b,_=polynomial(n,marked)
    d=a-t-b
    bounds[n]=d
    assert d==Q(saved['lower'])
    print('root traces checked at',Q(n,8),'certified millionths',d*10**6//1,flush=True)
assert min(bounds.values())-Q(8,5)*Q(1,8)**2/8 > Q(3,80)
assert bounds[8]>Q(1,20) and K<52
print('Actual componentwise walk radii through degree 48 checked in both backgrounds.')
# Worst nonsaturated mass, uniform derivative minimum at maximal |m| in the integral
r=Q(5,8)
assert (3*r*r/8)**2 > Q(3,80)**2*(2+r*r)**3
assert Q(11,8)**2<4
for L,q,cap,local,target in [(52,Q(11,16),Q(1,2000),Q(3,80),Q(149,2000)),
                             (52,Q(1,2),Q(1,10**9),Q(1,20),Q(99,1000))]:
    assert 32*L*L*q**L<cap and (L+1)**2*q<L**2 and 2*local-cap>=target
    print('L >=',L,'width <',cap,'gap >',target)
assert 2*(1-Q(11,16))==Q(5,8) and 2*(1+Q(11,16))==Q(27,8)
assert Q(3,8)**2/27 > Q(1,16)**2
print('All rational curvature, interpolation, chord error and finite-size bounds pass.')
