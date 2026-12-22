"""Exact mod-three string commutators on closed trivalent surfaces and genus costs."""
import budget
from collections import Counter
from itertools import product
from sympy import symbols,cancel
def rank(rows):
    piv={}
    for row in rows:
        v={i:u%3 for i,u in enumerate(row) if u%3}
        while v:
            i=min(v)
            if i not in piv:
                piv[i]={j:(u*v[i])%3 for j,u in v.items()}
                break
            k=v[i]
            for j,t in piv[i].items():
                w=(v.get(j,0)-k*t)%3
                if w:v[j]=w
                else:v.pop(j,None)
    return len(piv)
# branch across consecutive color-0 edges on a dual-lattice straight path.
for genus,L in [(1,3),(2,4),(2,6)]:
    keys=list(product(range(genus),range(L),range(L)))
    def opposite(v,c):
        A,t,i,j=v
        step=1 if A==0 else -1
        h=int(genus==2 and c==0 and (i+j)%L==0 and i<L//2)
        return 1-A,t^h,(i+step*(c==1))%L,(j+step*(c==2))%L
    V=[(b,*key) for b in range(2) for key in keys]
    E=[(v,c) for v in V if not v[0] for c in range(3)]
    def edge(v,c):return (v if not v[0] else opposite(v,c),c)
    assert all(opposite(opposite(v,c),c)==v for v in V for c in range(3))
    darts={(v,c) for v in V for c in range(3)};faces=[]
    while darts:
        start=min(darts);v,c=start;path=[]
        while (v,c) in darts:
            darts.remove((v,c));path.append((v,c));v,c=opposite(v,c),(c+1)%3
        assert (v,c)==start
        faces.append(path)
    assert len(V)-len(E)+len(faces)==2-2*genus
    assert Counter(map(len,faces))[12]==2*(genus-1)
    # construct one fundamental loop per edge outside a spanning tree
    seen={V[0]:[]};todo=[V[0]];cotree=set(E)
    while todo:
        v=todo.pop()
        for c in range(3):
            u=opposite(v,c)
            if u in seen:continue
            cotree.remove(edge(v,c))
            seen[u]=seen[v]+[(v,c)]
            todo.append(u)
    assert len(seen)==len(V)
    def flow(path):
        ctr=Counter()
        for v,c in path:ctr[edge(v,c)]+=1-2*v[0]
        return [ctr[e]%3 for e in E]
    loops=[flow(seen[v]+[(v,c)]+[(opposite(w,r),r) for w,r in seen[opposite(v,c)][::-1]]) for v,c in sorted(cotree)]
    assert rank(loops)==len(E)-len(V)+1 and rank([flow(f) for f in faces])==len(faces)-1
    def string(u):
        vout=[]
        for v in V:
            a,b,c=[(1-2*v[0])*u[E.index(edge(v,i))]%3 for i in range(3)]
            assert (a+b+c)%3==0
            vout.append((b,(-a)%3))
        for v,h in E:
            P,Q=[(1,0),(0,1),(-1,-1)][h]
            assert sum(vout[V.index(x)][0]*Q-vout[V.index(x)][1]*P for x in (v,opposite(v,h)))%3==0
        return vout
    def cross(a,b):return sum(x*q-y*p for (x,y),(p,q) in zip(a,b))%3
    basis=list(map(string,loops))
    assert all(cross(string(flow(f)),u)==0 for f in faces for u in basis)
    assert rank([[cross(a,b) for a in basis] for b in basis])==2*genus
    print('surface g,L,V,E,face degrees, commutator rank, level divisor',genus,L,len(V),len(E),Counter(map(len,faces)),2*genus,3**genus)
d=symbols('d')
assert cancel((1+d*d)*(1+1/d**2)-(4+(d-1/d)**2))==0
print('residual genus two for rank-two multiplicity m is 4 + m^2')
assert 45//9==5 and 45%9==0 and 45//9-4==1
assert all((10*i+14*j)%40 for i,j in product([1,-1],repeat=2))
print('allowed c mod 8 in fifths',sorted((10*i+14*j)%40 for i,j in product([1,-1],repeat=2)))
