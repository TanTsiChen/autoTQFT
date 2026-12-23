"""Bare physical return through the ten-level satellite cluster, before sorting.
Use the shifted signs on the *intermediate* data word. Pure rational arithmetic.
"""
import limits
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
def inner(a,b):return sum(x*y for x,y in zip(a,b))
def solve(H,v):
    # Positive pivots, no eigenvalue or vector search.
    T=[list(row)+[v[i]] for i,row in enumerate(H)]
    n=len(v)
    for i in range(n):
        assert T[i][i]>0
        T[i]=[x/T[i][i] for x in T[i]]
        for j in range(n):
            if i!=j:
                T[j]=[a-T[j][i]*b for a,b in zip(T[j],T[i])]
    return tuple(row[-1] for row in T)
signs=(1,-1)
tags=list(product(signs,repeat=2))*2
def gram(w,c,z):
    D=([1,2] if c>0 else [2,1])+[1+2*((i!=w[k//4*2])+(j!=w[k//4*2+1])) for k,(i,j) in enumerate(tags)]
    H=[[(D[i]+z if i==j else (-F(1,8) if (i<2)!=(j<2) else F(0))) for i in range(10)] for j in range(10)]
    ports=[[1,1]+[0]*8,[1,-1]+[0]*8,[0,0]+[i*j for i,j in tags]]
    cols=[solve(H,v) for v in ports]
    return [[inner(u,v) for v in cols] for u in ports]
def bit(w,i):return (w>>i)&1
def sign(w):return 1-2*(w%2)
# two bits per site in order x, y, b, -x, -y, -b, origin
def read(w):return tuple(sign(bit(w,j)) for j in (6,1,5,2))
def central(w):return sign(bit(w,12)*bit(w,13))
def idle(w):return sign(bit(w,8)*bit(w,11))
moves=((1<<6)|(1<<1),(1<<9)|(1<<10),0)
for z in (F(0),F(4,15)):
    cache={(w,c):gram(w,c,z) for w in product(signs,repeat=4) for c in signs}
    s=1/(z+1)+2/(z+3)+1/(z+5)
    a=1/((z+1)*(z+3)*(z+5))
    j,k=1/(z+1),1/(z+2)
    den=1-(j+k)*s/32
    flag=2*a*a*(j+k)/den
    base=2*s+2*((j+k)+(j*j+k*k)*s/32/den)+flag
    star=2*(j-k)/den
    count=0
    for w in range(1<<14):
        real=defaultdict(int);imag=defaultdict(int)
        for i,op in enumerate(moves):
            mid=w^op
            G=cache[read(mid),central(mid)]
            for h,op2 in enumerate(moves):
                t=G[h][i]*(idle(mid) if i==1 else 1)*(idle(mid) if h==1 else 1)
                if (i==2)==(h==2):real[op^op2]+=t
                else:imag[op^op2]+=t if i==2 else -t
        assert not any(imag.values())
        r,l,h,k=read(w)
        assert real=={0:base+flag*r*l*h*k,moves[0]^moves[1]:star*central(w)*idle(w)}
        count+=1
    print('shift',z,'pre-sort physical words',count,'two mixed residuals identically zero')
