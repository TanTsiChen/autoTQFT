# [X^2 : Y] in C_A = (Vec_{S6})^{S5}: X = 6-cycles (trivial stabilizer), Y = 5-cycles through point 5 (0-indexed).
import itertools
def comp(p,q): return tuple(p[q[i]] for i in range(6))   # (p∘q)(i)=p(q(i))
def inv(p):
    r=[0]*6
    for i,x in enumerate(p): r[x]=i
    return tuple(r)
def cyc(p):
    seen=set(); t=[]
    for i in range(6):
        if i in seen: continue
        l=0;j=i
        while j not in seen: seen.add(j); j=p[j]; l+=1
        t.append(l)
    return sorted(t)
P=list(itertools.permutations(range(6)))
six=[p for p in P if cyc(p)==[6]]
# fixed 5-cycle through 5: (0 1 2 3 5) fixing 4
g3=[0]*6; cycle=[0,1,2,3,5]
for a,b in zip(cycle,cycle[1:]+cycle[:1]): g3[a]=b
g3[4]=4; g3=tuple(g3)
for order in ("g1*g2","g2*g1"):
    c=sum(1 for g1 in six if cyc(comp(inv(g1),g3))==[6])
    print("6-cycles:",len(six)," factorizations of fixed 5-cycle as product of two 6-cycles:",c)
    break
# stabilizer check: elements of S5 (fixing point 5) commuting with a 6-cycle / with g3
S5=[p for p in P if p[5]==5]
print("S5 elems commuting with a 6-cycle:",sum(1 for k in S5 if comp(k,six[0])==comp(six[0],k)))
print("S5 elems commuting with g3:",sum(1 for k in S5 if comp(k,g3)==comp(g3,k)))
