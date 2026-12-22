"""Exact coefficient check for A237 (7)-(8). Run from REF5 with the private environment."""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import json


def advance(component):
    # Laurent monomials of a 2 x 4 magnetic cell, encoded by absolute x,y.
    # Apply 2A in a gauge with all vertical signs + and horizontal
    # sign - exactly at x even, y=1,2 mod 4.
    result = {}

    def add(x, y, a, b):
        u, v = result.get((x, y), (0, 0))
        result[x, y] = (u + a, v + b)

    for (x, y), (a, b) in component.items():
        add(x, y, 2*b, -2*a)
        h = (y % 4 in (1, 2))
        add(x-1, y, -2*b if h and x % 2 else 2*b, 0)
        add(x+1, y, 0, 2*a if h and not x % 2 else -2*a)
        add(x, y-1, a+b, -a-b)
        add(x, y+1, b-a, b-a)
    return result


K = 32
marked = [0]*(K+1)
for x in range(2):
    for y in range(4):
        for spin in [(1, 0), (0, 1)]:
            vector = {(x, y): spin}
            for r in range(K+1):
                marked[r] += sum(a*a+b*b for a, b in vector.values())
                if r < K:
                    vector = advance(vector)
assert all(h % 16 == 0 for h in marked)
marked = [h//16 for h in marked]
flat = [sum(comb(j,k)*comb(2*k,k)**2*2**(2*j-k)
            for k in range(j+1)) for j in range(K+1)]
weights = [Q(comb(2*j,j), 4**j*(2*j-1)) for j in range(1,K+1)]
tail = 3*(1-sum(weights))*Q(8,9)**(K+1)
polynomial = 3*sum(w*sum(Q(comb(j,k)*(marked[k]-flat[k]), (-36)**k)
                         for k in range(j+1))
                   for j,w in enumerate(weights,1))
bound = polynomial - tail
assert Q(1,25) < Q(40399,10**6) < bound < Q(40400,10**6)
data = json.loads(Path('../A/results/phys_moments.json').read_text())
assert (flat,marked) == (data['flat'],data['marked'])
assert Q(data['per_site']) == bound
print("All 66 coefficients agree. Lower bound:", bound)
for L,ratio in [(84,Q(4,5)),(120,Q(5,6))]:
    width = 24*L*L*ratio**L
    assert width < Q(1,500) and Q((L+1)**2,L**2)*ratio < 1
    print("L =", L, "width in units J, millionths rounded up:", -(-width*10**6//1))
assert (2+Q(101,100)**2)**3 < 36 and Q(99,100)**2/16 > Q(3,50)
assert max(abs(1-a*a/5) for a in [Q(99,100),Q(301,100)]) < Q(5,6)
