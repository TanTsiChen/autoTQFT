"""Solve the C3-invariant fermionic cochain equation on the four-group."""
import budget
from itertools import product
def rot(x,t=1):return 1+(x+t-1)%3 if x else 0
def n(x,y):return int(bool(x and y and y!=rot(x)))
def rep(*xyz):return tuple(rot(x,-xyz[0]+1) for x in xyz)
for m in [2,4]:
    triples=list(product([1],range(1,4),range(1,4)))
    def row(*xyz):
        if not all(xyz):return [0]*9
        return [int(rep(*xyz)==u) for u in triples]
    mat=[]
    for a,b,c,d in product([1],range(1,4),range(1,4),range(1,4)):
        mat.append([x-y+z-t+u for x,y,z,t,u in zip(row(b,c,d),row(a^b,c,d),row(a,b^c,d),row(a,b,c^d),row(a,b,c))]+[-m//2*n(a,b)*n(c,d)])
    solutions=[x for x in product(range(m),repeat=9) if all(sum(u*v for u,v in zip(r,x+(1,)))%m==0 for r in mat)]
    print('modulus',m,'solutions',len(solutions),'first',solutions[:5],flush=True)
