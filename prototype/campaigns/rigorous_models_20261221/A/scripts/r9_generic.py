"""An exact specialization, using one repeated subspace on every oriented
matching edge. Full modular column ranks alone certify a characteristic-zero obstruction."""
import measure
measure.begin()
from itertools import product,combinations_with_replacement
from flint import nmod_mat
from functools import lru_cache
from collections import Counter
p=101
def array(a):return nmod_mat(a,p)
# Five independent tensor columns in an affine chart. The 4 bottom
# rows below fix the chart parameters over the integers.
D=[[int(i==j) for j in range(5)] for i in range(5)]
D+=[[4,-5,3,0,2],[3,2,0,6,7],[2,8,-5,1,4],[-1,3,8,-2,5]]
def slot(a,b,j):
    return D[a*3+b][j]
@lru_cache(None)
def link(l,r):
    A=[]
    for x,y in product(range(3),repeat=2):
        B=[]
        for u,v in product(range(5),repeat=2):
            B.append(sum(slot(*((i,x) if l==0 else (x,i)),u)*slot(*((i,y) if r==0 else (y,i)),v) for i in range(3)))
        A.append(B)
    return A
@lru_cache(None)
def lift(k,l,r):
    out=[]
    for a,b in product(range(5),repeat=2):
        slots=[]
        for u,v in product(range(5),repeat=2):
            w=[u,a,b];w.insert(k,v)
            slots.append(sum(i*5**j for j,i in enumerate(w)))
        for row in link(l,r):
            x=[0]*625
            for s,v in zip(slots,row):x[s]=v
            out.append(x)
    return out
if __name__=='__main__':
    for E in combinations_with_replacement(list(product(range(2),repeat=2)),3):
        R=array(sum([lift(k,*e) for k,e in enumerate(E,1)],[]))
        print(E,'nullity',625-R.rank(),flush=True)
