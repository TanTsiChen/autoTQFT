# Independent conjugacy-class counts for permutation groups given by generators (BFS closure + class union).
import sys, math, numpy as np
def closure(gens):
    n=len(gens[0]); idt=tuple(range(n)); seen={idt}; frontier=[idt]; G=[idt]
    gens=[tuple(g) for g in gens]
    while frontier:
        nf=[]
        for h in frontier:
            for g in gens:
                x=tuple(g[i] for i in h)
                if x not in seen: seen.add(x); nf.append(x); G.append(x)
        frontier=nf
    return G
def nclasses(G,gens):
    # conjugacy classes = orbits under conjugation by generators
    idx={g:i for i,g in enumerate(G)}; parent=list(range(len(G)))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for g in gens:
        g=tuple(g); n=len(g); gi=[0]*n
        for i,x in enumerate(g): gi[x]=i
        for h in G:
            # g h g^-1 : i -> g[h[gi[i]]]
            c=tuple(g[h[gi[i]]] for i in range(n))
            a,b=find(idx[h]),find(idx[c])
            if a!=b: parent[a]=b
    return len({find(i) for i in range(len(G))})
def cyc(*cs,n):
    p=list(range(n))
    for c in cs:
        for a,b in zip(c,c[1:]+c[:1]): p[a]=b
    return p
groups={}
# A5 on 5 points
groups['A5']=[cyc((0,1,2),n=5),cyc((0,1,2,3,4),n=5)]
# PSL(2,7) on 7 points
groups['PSL(2,7)']=[cyc((0,1,2,3,4,5,6),n=7),cyc((1,2,4),(3,6,5),n=7),cyc((0,6),(2,3),n=7)]
# A6
groups['A6']=[cyc((0,1,2),n=6),cyc((1,2,3,4,5),n=6)]
# A7
groups['A7']=[cyc((0,1,2),n=7),cyc((0,1,2,3,4,5,6),n=7)]
# M11 on 11 points (standard ATLAS-style generators)
groups['M11']=[cyc((0,1,2,3,4,5,6,7,8,9,10),n=11),cyc((2,6,10,7),(3,9,4,5),n=11)]
# M22 on 22 points: generators from ATLAS (1-indexed converted)
m22a=[(1,13),(2,8),(3,16),(4,12),(6,22),(7,17),(9,10),(11,14)]
m22b=[(1,22,3,21),(2,18,4,13),(5,12),(6,11,7,15),(8,14,20,10),(17,19)]
groups['M22']=[cyc(*[tuple(x-1 for x in c) for c in m22a],n=22),cyc(*[tuple(x-1 for x in c) for c in m22b],n=22)]
for name,gens in groups.items():
    G=closure(gens); k=nclasses(G,gens); o=len(G)
    ratio=math.log(o)/(k-1); bound=((5+5**0.5)/2)**(k-1)
    print(f"{name}: |G|={o} k={k} ln|G|/(k-1)={ratio:.3f} (threshold 1.286)  |G| <= 3.618^(k-1)={bound:.0f}: {o<=bound}")
