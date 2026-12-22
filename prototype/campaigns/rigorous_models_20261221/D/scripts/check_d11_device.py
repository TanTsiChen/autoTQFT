"""Two literal bridge allocations, Fourier cancellation, exact nonlinear pickup inequalities."""
import budget,json
from fractions import Fraction as F
from itertools import product
from math import factorial
from collections import Counter
from pathlib import Path
src=json.loads(Path('results/r11/d187.json').read_text())
rows=src['rows']; probes=src['probes']
out=Path('results/r11')
assert {b:sorted({t[3] for row in rows for t in row['ports'][1:] if t[0]==b}) for b in 'ABOI'}==probes
assert max(map(len,probes.values()))==11 and sum(map(len,probes.values()))==27
special=[(b,k) for b in 'OI' for k in probes[b] if k in ('21','41','54')]
assert len(special)==6
def exp_bound(x):
    # positive Taylor terms and geometric ratio after 100
    m=100
    u=sum(x**i/factorial(i) for i in range(m))
    return u,u+x**m/factorial(m)/(1-x/(m+1))
t=F(49,4)
el,eu=exp_bound(t/2)
assert 450<el<eu<500 and exp_bound(F(2))[0]>7
# Norm of the inverse acting on the nonvacuum condition. Sum Poisson directly with a tail.
s=sum(t**n/(factorial(n)*n*n) for n in range(1,101))
tail=t**101/factorial(101)/(101**2)/(1-t/102)
delta=F(1,5000)
assert F(1,12*450)<delta and (s+tail)/el**2/(1-delta)**2<F(1,9)**2
# Other modes can be noncommuting. Bound each one relative to its own vacuum component.
depth=F(1,12); tau=F(1,16); base=F(1,32)
# On vacuum the sine and cosine columns are orthogonal. On the excited
# complement their linear combination requires the full norm.
norm=F(5,48)
assert norm**2==depth**2+tau**2
assert max(11*base,3*norm+2*base)<F(1,2)
ordinary=F(1,40);gauge=F(1,96)
assert depth/9/(1-norm/(1-delta))<gauge
assert base**2/2/(1-base)**2<ordinary**2
assert 1-2*11*ordinary**2>F(49,50)
assert 4*(1+ordinary**2)*10*ordinary**2<F(1,6)**2
assert 4*(1+gauge**2)*(2*gauge**2+2*ordinary**2)<F(1,12)**2
err=2*norm*gauge/9+gauge**2
assert err<F(1,2800)
# Vacuum orthogonal cosine variance exceeds .49. Number expectation <= t/2 + 1/100.
assert F(1,2)-F(1,450**2)>F(49,100)
assert t/2*(1+F(1,450**4))+norm*gauge<F(25,4)
B=F(49,100)**2/F(25,4)
assert F(1,500)-F(1,2800)>0 and F(1,450)-2*depth*B+F(1,2800)<0
assert (2*tau*(B-F(1,9*12))-F(1,2800))/(1+gauge**2)>F(1,320)
B0=F(3,7)**2/(F(4,7)+base*ordinary)
err0=2*base*ordinary*F(3,4)+ordinary**2
assert (2*base*(B0-F(1,2*6))-err0)/(1+ordinary**2)>F(1,80)
print('mode resolvents, tails, all cosine faces, direct > 49/50, ordinary > 1/80, compensated > 1/320')
for comp in (True,False):
    taps=[{'box':b,'pair':k,'shunt':comp and (b,k) in special} for b in 'ABOI' for k in probes[b]]
    arms=[]
    for idx,row in enumerate(rows):
        src,*reads=row['ports']
        coeff=row['k']
        sign=1 if coeff in (1,'mJ') else -1
        def put(wind,s):
            arms.append(dict(row=idx,source=src,read=reads,wind=list(wind),sign=s,
                       gain=('offset' if not wind else 'vary first pickup')))
        if len(reads)<3:
            put([1]*len(reads),sign)
            continue
        assert len(reads)==3 and src[0] in 'AB' and reads[0][0] in 'AB' and src[:3]!=reads[0][:3]
        assert all((b,k) in special for b,x,y,k in reads[1:])
        windings=[(1,1,1)] if comp else [(1,i,j) for i,j in product([-1,1],repeat=2)]
        poly=Counter()
        for r,s,h in windings:
            f=-sign*s*h
            put((r,s,h),f)
            for label,val in zip(['scc','csc','ccs','sss'],[r,s,h,-r*s*h]):
                if comp and 'c' in label[1:]:continue
                poly[label]+=f*val
        assert {k:v for k,v in poly.items() if v}=={'sss':sign*len(windings)}
    sh=sum(t['shunt'] for t in taps)
    assert len(arms)==(84 if comp else 225)
    assert len(arms)+len(taps)+sh==(117 if comp else 252)
    ratio=F(1,2**22 if comp else 2**15)
    assert ratio/4 < F(49,50*80)*(F(1,320**2) if comp else F(4,80**2))
    assert ratio*F(11,8)<F(49,50) and ratio<F(49,50*320)
    print('compensated',comp,'J/E',ratio,'parity probes',len(taps),'shunts',sh,'arms',len(arms),'weak links',sh+len(taps)+len(arms))
    name='compensated' if comp else 'balanced'
    (out/(name+'.json')).write_text(json.dumps(dict(ratio=str(ratio),taps=taps,arms=arms),indent=1)+'\n')
