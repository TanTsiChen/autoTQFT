"""A178-A179. Local witnesses for the clock positions through 17 and a
positive bare two-edge support test. No use of any generator or gap code."""
from fractions import Fraction as Q
from itertools import product,combinations
from flint import fmpq_poly as Poly
import measure
measure.begin()
weights=[1,Q(17,26),Q(7,26)]
# Independent inward blocking test. Compute the physical amplitudes at
# the two selected centers after applying the intermediate rotation.
O=[[1,0,0],[0,Q(12,13),-Q(5,13)],[0,Q(5,13),Q(12,13)]]
held=[sum(x*y for x,y in zip(row,weights)) for row in O]
assert held==[1,Q(1,2),Q(1,2)]
def amp(p,d,r):
    # All other centers are at root, except D_d at 18 (d=6 means none).
    k,b=divmod(p,3)
    if k>d:return Q(0)
    return r**(k+6*int(d!=6))*(held if d==k else weights)[b]
for r in [Q(4,7),Q(9,14)]:
    pairs=0
    for p,q in combinations(range(18),2):
        d=p//3
        assert amp(p,6,r)*amp(q,d,r)-amp(q,6,r)*amp(p,d,r)
        pairs+=1
    assert all(amp(p,p//3,r) for p in range(18))
    print('ratio',r,'nonzero two-row minors',pairs,'and 18 individual blockers against the entire suffix')
# A vacancy at one selected clock bit has an alternative occupied
# nonholder. Check the same for a word with both selected bits vacant.
assert all(set(range(3))-{p,q} for p in range(19) for q in range(19))
def k(p):return p//3 if p>=0 else 0
def allowed(p,q,d):return not (k(p)>d and k(q)>(d+3)%6)
assert all(allowed(x,y,d) for x,y,d in product(range(-1,12),range(-1,12),range(6)))
for x,y,d in product(range(-1,15),range(-1,15),range(6)):
    assert allowed(x,y,d)==(not ((d==3 and k(x)==4 and k(y)>0) or (d==0 and k(y)==4 and k(x)>0)))
# Aggregate allowed letters by hold count, then count face-to-face
# configurations directly without using the two-state recurrence.
T=[[13,3],[4,0]]
def mul(A,B):
    return [[sum(x*y for x,y in zip(a,b)) for b in zip(*B)] for a in A]
R=[[1,0],[0,1]]
for n in range(1,11):
    R=mul(R,T)
    tr=R[0][0]+R[1][1]
    assert tr>=13**n
    if n<7:
        count=0
        for pat in product(range(5),repeat=n):
            if all(a!=4 or b==0 for a,b in zip(pat,pat[1:]+pat[:1])):
                count+=4**pat.count(0)*3**(n-pat.count(0))
        assert count==tr
    if n in (2,3,10):print('row length',n,'trace',tr)
# Independently sum all tree-stub labels before marginalization.
# Work in Q[d]/(d^2-d-1) without taking numerical roots.
d=Poly([0,1]);mod=d*d-d-1
one=Poly([1]);D=one+d*d
dim=[one,d]
for L in range(1,6):
    W={}
    for internal in product(range(2),repeat=L):
        wt=Poly()
        for stub in product(range(2),repeat=L+3):
            if sum(stub[:2])+internal[0]==1 or sum(stub[-2:])+internal[-1]==1:continue
            if any(internal[j]+stub[2+j]+internal[j+1]==1 for j in range(L-1)):continue
            v=one
            for s in stub:v*=dim[s]
            wt+=v
        expect=D**2
        for i in internal:expect*=dim[i]**2
        assert (wt-expect)%mod==0
        W[internal]=wt
    assert (sum(W.values(),Poly())-D**(L+2))%mod==0
    for i,j in combinations(range(L),2):
        for a,b in product(range(2),repeat=2):
            total=sum((v for arr,v in W.items() if arr[i]==a and arr[j]==b),Poly())
            assert (total-D**L*dim[a]**2*dim[b]**2)%mod==0 and total%mod!=0
print('tree boundary sums, path lengths 1 through 5, all four two-edge weights nonzero')
print('13 independent clock letters per cell times eight data letters gives 104 per cell')
