"""Explicit A2-frame glues from ternary self-dual codes.

The stabilizer of the code under coordinate signs is determined exactly,
via the support graph of a systematic generator matrix over F3.
"""
from pathlib import Path
import json
import random
import numpy as np
import sympy as sp
from lattices import row_hnf

ROOT=Path(__file__).resolve().parents[1]


def rref3(A):
    A=A.copy()%3;r=0;piv=[]
    for j in range(A.shape[1]):
        ks=np.flatnonzero(A[r:,j])
        if not len(ks):continue
        k=r+int(ks[0]);A[[k,r]]=A[[r,k]]
        A[r]=(A[r]*int(A[r,j]))%3
        for i in range(A.shape[0]):
            if i!=r:A[i]=(A[i]-int(A[i,j])*A[r])%3
        piv.append(j);r+=1
        if r==A.shape[0]:break
    return A,piv


def blocks(C,piv):
    n=C.shape[1];adj=[set() for _ in range(n)]
    for i,p in enumerate(piv):
        for j in range(n):
            if j not in piv and C[i,j]:adj[p].add(j);adj[j].add(p)
    left=set(range(n));out=[]
    while left:
        block=set();stack=[min(left)]
        while stack:
            x=stack.pop()
            if x in block:continue
            block.add(x);stack.extend(adj[x]-block)
        left-=block;out.append(sorted(block))
    return out


def lattice_gram(C):
    n=C.shape[1];J=sp.diag(*[sp.Matrix([[2,-1],[-1,2]]) for _ in range(n)])
    glues=[]
    for row in C:
        v=[]
        for x in row:
            x=int(x);x=x if x!=2 else -1
            v += [sp.Rational(2*x,3),sp.Rational(x,3)]
        glues.append(v)
    B=row_hnf(sp.eye(2*n).col_join(sp.Matrix(glues)))
    G=B*J*B.T
    assert all(x.q==1 for x in G) and all(G[i,i]%2==0 for i in range(2*n)) and G.det()==1
    return [[int(x) for x in row] for row in G.tolist()]


def main():
    rng=random.Random(9051323);out=[]
    for n in [16,20]:
        tetracode=sp.Matrix([[1,1,1,0],[0,1,-1,1]])
        C0=np.array(sp.diag(*[tetracode for _ in range(n//4)]).tolist(),dtype=np.int64)%3
        for trial in range(33):
            C=C0.copy()
            for _ in range(trial):
                while True:
                    v=np.array([rng.randrange(3) for _ in range(n)],dtype=np.int64);norm=int(v@v)%3
                    if norm:break
                C=(C-2*norm*np.outer(C@v,v))%3
            C,piv=rref3(C)
            assert len(piv)==n//2 and np.all((C@C.T)%3==0)
            comps=blocks(C,piv)
            assert all(len(x)%4==0 for x in comps)
            G=lattice_gram(C)
            out.append({'c':2*n,'ternary_length':n,'trial':trial,'generator':C.tolist(),'pivots':piv,
                        'sign_character_blocks':comps,'exact_sign_stabilizer_rank':len(comps),
                        'Gram':G,'all_lift_rank_upper':n+len(comps),
                        'excluded':n+len(comps)<=5*(2*n)//8})
        print('A2 frame c',2*n,'33 code-lattice models PASS',flush=True)
    (ROOT/'results/ternary_frames.json').write_text(json.dumps({'seed':9051323,'models':len(out),
        'scope':'Coordinate negations of A2 blocks; not arbitrary permutations or all Z3-frame VOA automorphisms',
        'records':out},indent=2)+'\n')


if __name__=='__main__':main()
