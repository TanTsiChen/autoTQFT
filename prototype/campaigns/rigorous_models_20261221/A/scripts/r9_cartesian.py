"""Second proof of the finite star ranks via Pauli words and modular linear algebra.
Do not import any other constraint or tensor routines. Only full column ranks
are lifted from a prime field to characteristic zero."""
from flint import nmod_mat as Matrix
from itertools import product,combinations
from functools import lru_cache
from collections import Counter
import measure
measure.begin()
P=101
assert 10*10%P==P-1
pauli=[Matrix(a,P) for a in [[[0,1],[1,0]],[[0,-10],[10,0]],[[1,0],[0,-1]]]]
def ternary(k):return list(product(range(3),repeat=k))
@lru_cache(None)
def virtual(w):
    A=Matrix([[1,0],[0,1]],P)
    for letter in w:A=A*pauli[letter]
    return [int(x) for x in A.entries()]
# Take the nine rows of the actual projectors multiplied by six.
def proj(J):
    K=[]
    for a,b in ternary(2):
        row=[]
        for c,d in ternary(2):
            f=int((a,b)==(c,d));g=int((b,a)==(c,d));h=int(a==b and c==d)
            row.append([2*h,3*(f-g),3*(f+g)-2*h][J])
        K.append(row)
    R,r=Matrix(K,P).rref()
    assert r==2*J+1
    return [[int(R[a,j]) for j in range(9)] for a in range(r)]
def lift(n,i,j,dim,rows):
    assert i<j
    out=[]
    for w in product(range(dim),repeat=n-2):
        x=w[:i]+(0,)+w[i:j-1]+(0,)+w[j-1:]
        h=sum(v*dim**r for r,v in enumerate(x))
        slots=[h+a*dim**i+b*dim**j for a,b in product(range(dim),repeat=2)]
        for r in rows:
            z=[0]*dim**n
            for t,a in zip(slots,r):z[t]=a
            out.append(z)
    return out
def restrict(n,links):
    R=Matrix(sum([lift(n,i,j,3,proj(2)) for i,j in links],[]),P)
    return R.rank()
assert restrict(4,[(0,1),(0,2),(0,3)])==81
for n in [2,3]:
    assert restrict(n,[(j,j+1) for j in range(n-1)])==3**n-4
    assert Matrix([virtual(x) for x in ternary(n)],P).rank()==4
    # the four-dimensional lower bound is exact also over C by the Pauli anticommutator
print('spin-two star full rank 81. Open segments have rank deficits 4 and 4.')
@lru_cache(None)
def contact(n,i,J):
    B=[]
    for w in ternary(n-1):
        for y in range(3):
            K=Matrix([[p*q for p in virtual(w[:i]+(a,)+w[i:]) for q in virtual((y,b))] for a,b in ternary(2)],P)
            B.extend((Matrix(proj(J),P)*K).tolist())
    R,r=Matrix(B,P).rref()
    return [[int(R[a,j]) for j in range(16)] for a in range(r)]
# Use translations of the compressed rows with the other two virtual matrix
# entries spectators. Take every ordered endpoint assignment including permutations.
@lru_cache(None)
def expanded(n,l,J,k):return lift(4,0,k,4,contact(n,l,J))
for n in [2,3]:
    counter=Counter()
    for attachment in product(range(n),repeat=3):
        for labels in ternary(3):
            rows=sum([expanded(n,a,j,q) for q,(a,j) in enumerate(zip(attachment,labels),1)],[])
            assert Matrix(rows,P).rank()==256,(n,attachment,labels)
            counter[tuple(sorted(labels))]+=1
    print('central length',n,'all',sum(counter.values()),'ordered stars, each rank 256 mod',P,flush=True)
