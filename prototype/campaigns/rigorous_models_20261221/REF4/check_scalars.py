"""Small integer checks of the C138 scalar conclusions, using the recorded certificates."""
from pathlib import Path
import json
from fractions import Fraction as F
folder = Path('../C/results/r10')
c = json.loads((folder / 'c138_gap.json').read_text())
D = 10**7
assert c['den'] == D and c['gap'] == 451000
a,b,z = [c[k] for k in ('disk_lower','disk_upper','annulus_upper')]
assert (a,b,z) == (137879071,137879091,137398970)
W = c['base']
mass = sum(k*weight for p,k,weight in c['common'])
assert (mass,W*D) == (81600971472926280,200000000000000000)
assert (a-c['gap'])**160 * W*D > b**160 * (W*D-mass)
assert a-c['gap'] >= z
print('annulus numerator slack',a-c['gap']-z,'mass',mass)
bounds = [n for n,h in json.loads((folder/'c138_open.json').read_text())]
excess = [F((18*D-a)*(r+1)-18*(r*D-n),18*D) for r,n in enumerate(bounds)]
assert len(excess)==18 and excess[0] < F(47,200) and max(excess[1:]) < F(47,100)
print('maxima',excess[0],max(excess[1:]),'at',excess.index(max(excess[1:])))
assert (15**4-15**2-1)%101 == 0

# Two physical matrix elements illustrating the need for a summed corner.
terms = json.loads((folder/'c138_terms.json').read_text())['costs']
def entry(name, out, inp):
    return next((co for y,x,co in terms[name]['entries'] if y==out and x==inp),[0]*4)
edge = entry('edge_inner',[0,3,1],[2,0,2])
corner = entry('corner110',[3,3,2],[3,3,2])
assert edge==[0,1,0,-1] and corner==[3,0,-4,0]
print('edge and selected corner in t basis',edge,corner)

from math import comb
sizes = [2**(3-i)*3**i - (3+i) for i in range(4)]
assert sizes==[5,8,13,21]
assert [sum(comb(3,i)*n**p for i,n in enumerate(sizes)) for p in [1,2]]==[89,1165]
