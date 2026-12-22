"""Finite-group checks independent of the centre package. No quantum diagonalization."""
import budget
from collections import Counter
from itertools import product,permutations
from math import factorial
from fractions import Fraction as Q
def order(k):return (2**k)*factorial(k)
# rank_GF = product over j (1-x^j)^(-4 sigma_1(j)); use log derivative.
def sigma(i):return sum(d for d in range(1,i+1) if i%d==0)
def a(i):return 4*sum(d*sigma(d) for d in range(1,i+1) if i%d==0)
rank=[1]
for i in range(1,13):
    num=sum(rank[i-j]*a(j) for j in range(1,i+1))
    assert num%i==0
    rank.append(num//i)
    print(i,'group order',order(i),'category FPdim',order(i)**2,'rank',rank[i])
def test(k):
    # signed image integers +/-1 ... +/-k
    group=sorted(tuple(a*b for a,b in zip(p,s)) for p in permutations(range(1,k+1))
                 for s in product([1,-1],repeat=k))
    def mul(x,y):return tuple(x[i-1] if i>0 else -x[-i-1] for i in y)
    def inv(x):return tuple(x.index(i)+1 if i in x else -x.index(-i)-1 for i in range(1,k+1))
    def conj(g,x):return mul(mul(g,x),inv(g))
    def orbit(C,S):
        todo=set(S)
        while todo:
            rep=min(todo)
            cl={conj(h,rep) for h in C}
            assert cl<=todo
            yield rep,cl
            todo-=cl
    classes=dict(orbit(group,group))
    count=0;top=(0,);sizes=[]
    for z,cls in classes.items():
        K=[x for x in group if mul(z,x)==mul(x,z)]
        assert len(K)*len(cls)==len(group)
        c=len(list(orbit(K,K)))
        count+=c;sizes.append((len(cls),c))
        # Multiplicity for triples with TRIVIAL electric representations:
        # invariant K-vectors on ordered pairs x*y=z, x in A, y in B.
        pairs=Counter()
        lookup={r:s for s,C in classes.items() for r in C}
        for x,orb in orbit(K,group):
            y=mul(inv(x),z)
            pairs[lookup[x],lookup[y]]+=1
        for (x,y),n in pairs.items():top=max(top,(n,x,y,z))
    assert count==rank[k]
    print('B',k,'class size and k(centralizer)',sizes)
    print('max pure flux N among trivial charges',top)
    if k==3:
        # Orientation-preserving subgroup acts on the four body diagonals.
        diag=sorted(x for x in product((1,-1),repeat=3) if x[0]==1)
        images=set()
        for x in group:
            p=tuple(abs(h) for h in x)
            parity=sum(h<0 for h in x)+sum(a>b for j,a in enumerate(p) for b in p[j+1:])
            if parity%2:continue
            v=[]
            for t in diag:
                dest=[0]*3
                for j,h in enumerate(x):dest[abs(h)-1]=t[j]*(1 if h>0 else -1)
                v.append(diag.index(tuple(z*dest[0] for z in dest)))
            images.add(tuple(v))
        assert len(images)==24
        print('B3 orientation-preserving action on body diagonals has order 24.')
for k in [2,3,4]:test(k)

# Analytic family of pure electric multiplicities via inflation from S_k:
# indexed by partitions lambda, standard tensor V_lambda contains (#corners-1) V_lambda.
for r in (3,4,5):
    k=r*(r+1)//2
    print('electric multiplicity in B',k,'at least',r-1)
# Upper packing test: the fraction of positive minus negative swap eigenvalues.
for r in range(1,6):
    good=[(d,x) for d in (2,3,4) for x in range(d+1) if Q(2*x-d,d)==Q(1,2**r)]
    assert bool(good)==(r==1)
    print('simultaneous pairs',r,'possible (site dimension, + multiplicity)',good)
