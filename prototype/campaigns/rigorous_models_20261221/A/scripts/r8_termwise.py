"""A150 and A151. Rational ranks of local constraints only, no Hamiltonian diagonalization."""
from itertools import product, combinations
from fractions import Fraction as Q
import measure
measure.begin()
def rank(rows):
    echelon={}
    for row in rows:
        r=list(map(Q,row))
        for i in range(len(r)):
            if not r[i]:continue
            if i not in echelon:
                echelon[i]=[x/r[i] for x in r]
                break
            r=[x-r[i]*y for x,y in zip(r,echelon[i])]
    return len(echelon)
def basis(i,n):return [int(i==j) for j in range(n)]
# A150: in each selector and data sector, use a and b as two qutrit coordinates.
def e(a,b):return basis(3*a+b,9)
def rel(a,b,s=1):return [x-s*y for x,y in zip(a,b)]
for active,u,v in product([0,1],(1,-1),(1,-1)):
    rows=[rel(e(2,b),e(1,b),u) for b in range(3)]
    rows+=[rel(e(a,2),e(a,1),v) for a in range(3)]
    rows.append([0,0,0,2,-1,-1,0,-1,1])
    if active:
        rows.extend(rel(e(1,b),e(0,b)) for b in range(3))
    else:
        rows.extend(e(a,b) for a,b in product(range(3),repeat=2) if a or b)
    h=1-2*int(u==v==-1)
    z=[i*j for i in [1,1,u] for j in [1,h,h*v]] if active else e(0,0)
    assert all(sum(x*y for x,y in zip(row,z))==0 for row in rows)
    assert rank(rows)==8 and sum(x*x for x in z)==(9 if active else 1)
    # Terminal check x_{a0}=x_{a1} at every a conditioned on active.
    more=[rel(e(a,0),e(a,1)) for a in range(3)] if active else []
    assert rank(rows+more)==8+int(active and h==-1)
print('A150, all eight sign and selector sectors have nullity one, activated norms squared 9')
print('terminal comparison removes just the activated (-,-) sector')
# A151: test membership in the range of *every* pair marginal via coefficient slices.
# clock dimensions 3,3,3 and a single outside qutrit. The states have exactly one pulse.
def slices(psi,I):
    J=[j for j in range(4) if j not in I]
    slots=list(product(range(3),repeat=len(I)))
    rows={}
    for w,c in psi.items():
        v=tuple(w[j] for j in J)
        r=tuple(w[i] for i in I)
        rows.setdefault(v,[0]*len(slots))[slots.index(r)]+=c
    return list(rows.values())
def check(psi,consequence):
    for I in combinations(range(4),2):
        old=slices(psi,I)
        assert rank(old)==rank(old+slices(consequence,I))
def tagged(tags):
    return {tuple((1 if i==j else 0) for j in range(3))+(s,):x
          for i,row in enumerate(tags) for s,x in enumerate(row) if x}
# Only partial overlap of exterior spans, including a two-dimensional branch.
p=tagged([[1,0,0],[1,1,0],[0,0,1]])
p[(2,0,0,1)]=1
check(p,{(0,0,0,0):1,(0,0,0,1):1})
# Three nonorthogonal exterior lines in a plane, distinct but not jointly independent.
p=tagged([[1,1,0],[1,2,0],[1,3,0]])
for i in range(3):check(p,{w:x for w,x in p.items() if w[i]})
print('A151 pair supports passed for partial overlap and three pairwise disjoint exterior spans')
# A152. Two possible statuses of the first neighbor. Rows of the first three
# clock slices in an arbitrary pair of exterior vectors for its two statuses.
col=[[1,1],[Q(17,26),Q(1,2)],[Q(7,26),Q(1,2)]]
for I in combinations(range(3),2):assert rank([col[j] for j in I])==2
print('A152 every two of the first three slices recover the root component')
