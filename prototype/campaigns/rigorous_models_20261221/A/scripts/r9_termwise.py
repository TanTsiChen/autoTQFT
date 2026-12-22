"""Pair column spaces from exact finite tensors. No Hamiltonian diagonalization."""
from itertools import combinations, product
from collections import Counter
from flint import fmpq_mat
import measure
measure.begin()
def slices(W,I):
    I=tuple(I)
    J=sorted(set(range(len(W[0])))-set(I))
    out={}
    for w in W:
        row=out.setdefault(tuple(w[j] for j in J),[0]*(3**len(I)))
        pos=0
        for j in I:pos=3*pos+w[j]
        row[pos]+=1
    return list(out.values())
def rank(W,I):return fmpq_mat(slices(W,I)).rank()
W=[(2,0,0,0)]+[tuple([c-1]+[c*int(p==q) for p in range(3)]) for q in range(3) for c in (1,2)]
for j in range(4):
    assert rank(W,[j])==3
    print('star',j,'one-site counts',sorted(Counter(w[j] for w in W).values()))
    if j:
        S=slices(W,[0,j])
        assert sorted(sum(r) for r in S)==[1,1,1,1,3]
        assert fmpq_mat(S).rank()==3
        assert sorted(sum(a*a for a in row) for row in set(map(tuple,S)))==[1,1,3]
        assert [w[:j]+(0,)+w[j+1:] for w in W if w[j]==1]==[(0,0,0,0)]
        # Degree <=3 in every x. All 3 by 3 minors vanish by interpolation.
        for x in product(range(4),repeat=3):
            M=[[sum(x[b]*v[3*b+c] for b in range(3)) for c in range(3)] for v in S]
            assert fmpq_mat(M).rank()<=2
for I in combinations(range(4),2):
    assert rank(W,I)==rank(W+[(0,0,0,0)],I)
print('singular star, all leaves lower identically, all pair spans preserved')
def walk(w):
    h=0
    for x in w:
        h+=(0,1,-1)[x]
        if h<0:return False
    return h==0
W=[w for w in product(range(3),repeat=6) if walk(w)]
R=[rank(W,[i]) for i in range(6)]
Q={(i,j):rank(W,[i,j]) for i,j in combinations(range(6),2)}
print('Motzkin words',len(W),'single ranks',R,'pair ranks',Q)
assert len(W)==51 and Q[2,3]==6
for i in range(6):
    if R[i]==3:assert sum(Q[min(i,j),max(i,j)]<=R[j] for j in range(6) if i!=j)<3
print('no tight three-spoke star in the six-site Motzkin state')
