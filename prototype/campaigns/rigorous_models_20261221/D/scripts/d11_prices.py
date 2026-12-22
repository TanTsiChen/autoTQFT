"""Disseminate one 2x2 plaquette. Exact integer walks in the real two-sheet representation."""
import budget
from pathlib import Path
from math import comb
from fractions import Fraction as Q
import json
K=48
def moment(n,a):
    # quarter turns a=0,1,2. Original square has horizontal holonomy on its top edge.
    # Reflect its labelled vertices, including the direction of the edge.
    def link(x,y):
        return (-a if x%4==0 else a) % 4 if not x%2 and y%4 in (1,2) else 0
    total=[0]*(K+1)
    for i in range(2):
        v={(0,0,0):(1-i,i)}
        for j in range(K+1):
            total[j]+=sum(c*c+d*d for c,d in v.values())
            if j==K: break
            now={}
            def add(x,y,s,c,d):
                p,q=now.get((x,y,s),(0,0))
                now[x,y,s]=(p+c,q+d)
            def turn(s,c,k):
                f= -1 if (s+k)%4>=2 else 1
                return (s+k)%2,f*c
            for (x,y,s),(c,d) in v.items():
                if not (c or d):continue
                add(x,y,s,n*d,-n*c)
                h,b=turn(s,8*d,link(x-1,y))
                add(x-1,y,h,b,0)
                h,b=turn(s,-8*c,-link(x,y))
                add(x+1,y,h,0,b)
                add(x,y-1,s,4*(c+d),-4*(c+d))
                add(x,y+1,s,4*(d-c),4*(d-c))
            v=now
    return [Q(b,2) for b in total]
def f(n,m):
    R=Q(n+16,8)
    tail=p=Q(1)
    for j in range(1,K+1):
        z=sum(comb(j,i)*m[i]/(-(n+16)**2)**i for i in range(j+1))
        assert 0<=z<=1
        w=Q(comb(2*j,j),(2*j-1)*4**j)
        p-=w*z
        tail-=w
    return R*p,R*tail*z
out={}
for n in range(5,12):
    rows=[moment(n,a) for a in range(3)]
    vals=[f(n,r) for r in rows]
    costs=[vals[0][0]-vals[0][1]-p for p,t in vals[1:]]
    print('mass',Q(n,8),'ppm lower price per site per channel i, -1, twice i',
          [c*1000000//1 for c in costs+[2*costs[0]]],flush=True)
    out[n]={'moments':[[str(x) for x in r] for r in rows],'prices':[str(x) for x in costs]}
Path('results/r11/prices.json').write_text(json.dumps(dict(K=K,rows=out),indent=1)+'\n')
