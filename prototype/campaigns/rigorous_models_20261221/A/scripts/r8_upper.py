"""A149. Trial space at a single unfilled plaquette. Uses the physical block file.
All amplitudes and Rayleigh quotients used here are rational."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from math import comb
import json, measure
measure.begin()
C=json.loads(Path("results/r8_cell.json").read_bytes())
a,b,h,r=Q(17,26),Q(7,26),Q(1,2),Q(4,7)
assert a*a+b*b==2*h*h==Q(1,2)
assert 12*a-5*b==5*a+12*b==13*h
M=[]
for y,D in enumerate(C['lock']['diags']):
    m=[[Q(d) if i==j else Q(0) for i in range(4)] for j,d in enumerate(D)]
    for i,j,v in C['lock']['links']:m[i][j]=m[j][i]=Q(v)
    M.append(m)
def apply(m,z):
    return [sum(q*x for q,x in zip(row,z)) for row in m]
def energy(m,z):
    return sum(t*x for t,x in zip(apply(m,z),z))
open_kernel=[1,a,b,r]
blocked_kernel=[1,h,h,0]
assert apply(M[0],open_kernel)==apply(M[3],blocked_kernel)==[0]*4
# amplitudes after rotating either pair of intermediates if its partner holds
def joint(i,j):
    return ((blocked_kernel if j==3 else open_kernel)[i]*
            (blocked_kernel if i==3 else open_kernel)[j])
for j in range(4):
    assert apply(M[j],[joint(i,j) for i in range(4)])==[0]*4
lam=M[0][3][3]
assert (M[1][3][3]+M[2][3][3])/2<=lam==Q(35,208)
# mass at each data endpoint incl. all its leaf positions
masses=[Q(1)]*6
for name,j,ws,(lo,hi) in C['blocks']:
    move=name=='move'
    T=C['templates'][name+str(len(ws)-1) if move else name]
    norm=Q(0)
    for z,*etc in T['directions' if move else 'weights']:
        p=Q(T['offset'])+Q(T['slope'])*z.count('1')
        norm+=4*(p*p+1)/(p*p-1)**2 if move else 1/p**2
    masses[j]+=norm
    if move:masses[j+1]+=norm
# min-max profile, with intermediate leaves constant along each incoming star
R=[1/(lam*r**(2*k)) for k in range(1,7)]+[1/r**12]*5
total=sum(R)
f=[sum(R[j:])/total for j in range(12)]
assert f[0]==1 and f[-1]==0
for j in range(6):
    u,v=f[j:j+2]
    ideals=[x*u for x in open_kernel[:3]]+[r*v]
    assert energy(M[0],ideals)==lam*r**2*(v-u)**2
    assert energy(M[3],[u*q for q in blocked_kernel])==0
    costs=[]
    for y in range(4):
        vals=[joint(i,y)*(u if i<3 else v) for i in range(4)]
        costs.append(energy(M[y],vals))
    assert costs[3]==0 and costs[0]==lam*r**2*(v-u)**2
    assert costs[1]+costs[2]<=lam*r**2*(v-u)**2*(a*a+b*b)
ratios=[]
for k in range(7):
    # k thresholds enabled. When k<6 the 2 leaves at depth k+1 are retained.
    mass=sum(Q(3,2)*r**(2*j)*f[j]**2 for j in range(min(k+1,6)))
    cost=sum((f[j+1]-f[j])**2/R[j] for j in range(k))
    if k==6:
        mass+=r**12*sum(q*v**2 for q,v in zip(masses,f[6:]))
        cost+=r**12*sum((f[j+1]-f[j])**2 for j in range(6,11))
        assert cost==1/total
    ratios.append(cost/mass)
    print('prefix',k,'inverse bound floor',mass//cost if cost else 'infinite')
assert max(ratios)==ratios[-1]
# once-punctured torus triangulated by a diagonal in one rectangle
assert sum(sum(w)!=1 for w in product((0,1),repeat=3))==5
den=1//max(ratios)
print('effective diagonal bound',lam,'resistance',total,'largest quotient',max(ratios))
print('A149 gap <= J /',den)
Path('results/r8_upper.json').write_text(json.dumps(dict(diagonal=lam,resistance=total,
    endpoint_masses=masses,profile=f,ratios=ratios,denominator=den),indent=1,default=str)+'\n')
