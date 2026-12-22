"""Two exact moment sequences at each interpolation node. No finite-volume spectrum."""
import budget
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import json
K = 48
def marked(n):
    # 8A on the infinite square lattice. Horizontal gauge with flux at (even,even).
    moments=[0]*(K+1)
    for init in [(1,0),(0,1)]:
        v={(0,0):init}
        for j in range(K+1):
            moments[j]+=sum(c*c+d*d for c,d in v.values())
            if j==K: break
            nxt={}
            def bump(x,y,a,b):
                c,d=nxt.get((x,y),(0,0))
                nxt[x,y]=(a+c,b+d)
            for (x,y),(c,d) in v.items():
                if not (c or d): continue
                bump(x,y,n*d,-n*c)
                bump(x-1,y,(-8 if x%2 and y%4 in (1,2) else 8)*d,0)
                bump(x+1,y,0,(8 if not x%2 and y%4 in (1,2) else -8)*c)
                bump(x,y-1,4*(c+d),-4*(c+d))
                bump(x,y+1,4*(d-c),4*(d-c))
            v=nxt
    return [Q(k,2) for k in moments]

def flat(n):
    # 64 lambda = (128+n^2) + 8n (X+Y) +32 X Y, X=2cos kx, Y=2cos ky.
    # First take constant Y term of (a+bX+(b+cX)Y)^j.
    a,b,c=128+n*n,8*n,32
    def poly(i,a,b):
        return [comb(i,k)*a**(i-k)*b**k for k in range(i+1)]
    u=[poly(j,a,b) for j in range(K+1)]
    v=[poly(j,b,c) for j in range(K+1)]
    d=[0 if j%2 else comb(j,j//2) for j in range(K+1)]
    return [sum(comb(j,k)*d[k]*sum(f*g*d[t+s] for t,f in enumerate(u[j-k])
                                   for s,g in enumerate(v[k]))
                for k in range(0,j+1,2)) for j in range(K+1)]

def gap(n):
    a,b=flat(n),marked(n)
    assert a[:2]==b[:2]==[1,128+n*n] and b[2]-a[2]==2048
    R=Q(16+n,8)
    w=[Q(comb(2*j,j),(2*j-1)*4**j) for j in range(1,K+1)]
    def comp(seq,j):
        return sum(comb(j,k)*Q(seq[k],(-(16+n)**2)**k) for k in range(j+1))
    main=R*sum(w[j-1]*(comp(b,j)-comp(a,j)) for j in range(1,K+1))
    # For the negative tail of the lower estimate use the last flat moment.
    tail=R*(1-sum(w))*comp(a,K)
    bound=main-tail
    print('m',Q(n,8),'lower integer millionths',int(10**6*bound//1),
          'flat tail upper millionths',-int(-10**6*tail//1),flush=True)
    return dict(flat=a,marked=list(map(str,b)),lower=str(bound))
rows={n:gap(n) for n in range(5,12)}
Path('results/r10/moments.json').write_text(json.dumps(dict(K=K,rows=rows),indent=1)+'\n')
