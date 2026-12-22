"""Additional independent parity check at both masses. Exact elimination of skew
pencils in the real-space fundamental domain with both period shears."""
import measure
measure.begin()
from itertools import product
from collections import Counter
from flint import fmpq

def skew_sign(D):
    sign=1
    for p in range(0,len(D),2):
        r=next(i for i in range(p+1,len(D)) if D[p][i])
        if r!=p+1:
            D[r],D[p+1]=D[p+1],D[r]
            for row in D:row[r],row[p+1]=row[p+1],row[r]
            sign=-sign
        if D[p][p+1]<0:sign=-sign
        for j in range(p+2,len(D)):
            if not (D[p][j] or D[p+1][j]):continue
            for k in range(j+1,len(D)):
                D[j][k]+=(D[p+1][j]*D[p][k]-D[p][j]*D[p+1][k])/D[p][p+1]
                D[k][j]=-D[j][k]
    return sign
# Triangular periods (a,0),(b,c), using b=+L for the sheared lift.
for m in [1,2,5]:
    for L in [4,6]:
        ns=Counter()
        for a,b,c in [(L,0,L),(L,0,2*L),(2*L,0,L),(2*L,L,L)]:
            for z,w in product([1,-1],repeat=2):
                def target(i,j):
                    q,y=divmod(j,c)
                    p,x=divmod(i-b*q,a)
                    return 2*(x*c+y),z**abs(p)*w**abs(q)
                D=[[fmpq(0) for _ in range(2*a*c)] for _ in range(2*a*c)]
                for i,j in product(range(a),range(c)):
                    l,_=target(i,j)
                    D[l][l+1]=fmpq(m)
                    D[l+1][l]=-D[l][l+1]
                    for x,y,T in [(i+1,j,((0,2),(0,0))),(i,j+1,((1,1),(-1,-1)))]:
                        r,u=target(x,y)
                        for v,k in product(range(2),repeat=2):
                            D[l+v][r+k]=fmpq(u*T[v][k])
                            D[r+k][l+v]=-D[l+v][r+k]
                p=skew_sign(D)
                assert p==(-1 if m<4 and z==w==1 else 1)
                ns[p]+=1
        print('twice mass',m,'period',L,'Pfaffian sign over 16 twists',sorted(ns.items()))
