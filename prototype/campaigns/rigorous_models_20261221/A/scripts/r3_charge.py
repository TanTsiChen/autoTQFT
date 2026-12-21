"""Exact certificate by positive supersolutions on two paths. No eigenvalues."""
import measure
measure.begin()
from itertools import product
from flint import fmpq_mat,fmpq
from pathlib import Path
import json
def path(k):
    if k==1:return 1,{0}
    return k*3,set(range(3*(k//2),3*(k//2)+3))
def pair(a,b,q):
    n,s=path(a)
    m,t=path(b)
    vertices=list(product(range(n),range(m)))
    N=len(vertices)
    A=fmpq_mat(N,N)
    for i,(x,y) in enumerate(vertices):
        A[i,i]=int(x in s and y in t)-fmpq(1,q)
        for j,(u,v) in enumerate(vertices):
            if abs(x-u)+abs(y-v)==1:
                A[i,i]+=1
                A[i,j]=-1
    ones=fmpq_mat(N,1,[1]*N)
    try:r=A.solve(ones)
    except ZeroDivisionError:return None
    assert A*r==ones
    if all(r[j,0]>0 for j in range(N)):
        return [str(r[j,0]) for j in range(N)]
cert={}
for a in (1,2,3,4,5):
    for b in range(a,6):
        for q in (8,12,16,20,24,32,48,64,128):
            z=pair(a,b,q)
            if z:
                print(a,b,'certified floor 1/',q,flush=True)
                cert[str(a)+str(b)]=dict(q=q,vector=z)
                break
Path('results/r3_charge.json').write_text(json.dumps(cert,indent=1)+'\n')
