"""Exact path recursion, with bounds on the sizes of constraint spaces."""
from r9_generic import *
def grow(B,l,r):
    y=B.ncols();x=B.nrows()//5
    if 5*y>1300 or 9*x>1300:raise ValueError((x,y))
    term=link(l,r)
    A=array([[row[5*i+j] for i in range(5)] for row in term for j in range(5)])
    rows=[]
    for m in range(x):
        w=A*array([[int(B[m*5+i,k]) for k in range(y)] for i in range(5)])
        for i in range(9):rows.append([int(w[5*i+j,u]) for u in range(y) for j in range(5)])
    M=array(rows)
    N,d=M.nullspace()
    if d==0:return None
    return array([[int(N[i,j]) for j in range(d)] for i in range(5*y)])
def search(B,path,d):
    if d==0:
        print(path,'remaining',B.ncols(),flush=True)
        return
    for e in product(range(2),repeat=2):
        N=grow(B,*e)
        ans[len(path)+1,N.ncols() if N is not None else 0]+=1
        if N is not None:search(N,path+[e],d-1)
ans=Counter()
search(array(D[:5]),[],4)
print(sorted(ans.items()))
