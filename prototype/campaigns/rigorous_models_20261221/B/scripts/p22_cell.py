"""Bare-word transition rules, partial frozen occupations, exact local response."""
import limits
from collections import Counter,defaultdict
from itertools import product
from sympy import Matrix,eye,Rational as R,I,symbols,simplify,factor
L=(0,2,1,-1) # 2 means e on A,B or f on C
signs=(1,-1)
def bad(q,a,b,c):
    A,B,C=q
    if A and B:yield (0,1)
    if C==2 and not A:yield (0,2)
    if C in signs and not B:yield (1,2)
    for j,s in enumerate((a,c,a*b)):
        if q[j]==-s:yield (j,)
def arrows(q):
    # Column to row. Fourth entry records phase exponents on SW,E,NE,N.
    A,B,C=q
    for s in signs:
        if A==s:yield (2,B,C),(0,),0,(s,0,0,0)
        if B==2:yield (A,s,C),(1,),0,(0,0,-s,0)
        if C==0:yield (A,B,s),(2,),0,(0,0,0,-s)
        if A==C==0:yield (s,B,2),(0,2),1,(0,)*4
        for h in signs:
            if B==C==0:yield (A,s,h),(1,2),1,(0,)*4
    if C==2:yield (A,B,0),(2,),0,(0,1,0,0)
    if A==2 and B==0:yield (0,2,C),(0,1),0,(0,)*4
def network(abc):
    vertices=list(product(L,repeat=3))
    frozen={q:set(bad(q,*abc)) for q in vertices}
    adj={q:[] for q in vertices}
    for q in vertices:
        for r,s,weak,exps in arrows(q):
            if any(set(u).intersection(s) for u in frozen[q]|frozen[r]):continue
            assert frozen[q]==frozen[r]
            adj[q].append((r,weak,exps))
            adj[r].append((q,weak,tuple(-x for x in exps)))
    return adj,frozen
def energy(q):
    return 3*sum(int(bool(v)) for v in q[:2])+int(bool(q[2]))
def flux():
    recip=None
    total=Counter()
    z=symbols('z')
    for a,b,c in product(signs,repeat=3):
        graph,frozen=network((a,b,c))
        exc=[q for q,defects in frozen.items() if not defects and any(q)]
        assert len(exc)==8
        source=sorted((r for r,w,f in graph[(0,0,0)]),key=lambda q:q[0]==0)
        assert source==[(a,0,2),(0,c,a*b)]
        for q in graph:
            if frozen[q]:
                assert not any(w for _,w,_ in graph[q])
                assert energy(q)-len(graph[q])>=1
                total['frozen rows']+=1
        # Accumulate transport from the physical entrance. No assumed gauge fixing.
        phases={source[0]:(0,)*4}
        todo=[source[0]]
        M=Matrix.diag(*map(energy,exc))
        while todo:
            q=todo.pop()
            for r,w,f in graph[q]:
                if w:continue
                nr=tuple((u+v)%3 for u,v in zip(phases[q],f))
                if r in phases:assert phases[r]==nr
                else:todo.append(r);phases[r]=nr
                M[exc.index(r),exc.index(q)]=-1
        assert len(phases)==8 and M==M.T
        assert phases[source[1]]==tuple(u%3 for u in (a,1,-c,-a*b))
        assert sum(int(i==-1) for i in M)==18
        indices=list(map(exc.index,source))
        M=M+z*eye(8)
        block=M.inv(method='DM').extract(indices,indices).applyfunc(factor)
        if recip is None:recip=block
        assert block==recip
        total['flat and curved frame triples']+=1
    print('plaquette',dict(total))
    print('endpoint resolvent',recip)
    resp=recip.subs(z,0)
    print('W constant and W+adjoint',resp.trace(),resp[0,1])
    assert resp[0,1]==R(49,7344) and sum(resp)==R(17,27)
def triplet():
    z=symbols('z')
    for a,b,c,d in product(signs,repeat=4):
        f=c-I*d
        v=Matrix([a,0,I*b])
        J=Matrix([[0,f,0],[f.conjugate(),0,f],[0,f.conjugate(),0]])
        assert (J**3-4*J).applyfunc(simplify)==J*0
        assert (v.H*J*v)[0]==0 and (v.H*(J**2)*v)[0].expand()==4+4*a*b*c*d
        r=factor((v.H*((3+z)*eye(3)-J).inv()*v)[0])
        wanted= (1/(z+1)+1/(z+5)) if a*b*c*d==1 else 2/(z+3)
        assert simplify(r-wanted)==0
    print('16 circular polarized Zeeman responses. G=+ 6/5, G=- 2/3')
if __name__=='__main__':
    flux();triplet()
