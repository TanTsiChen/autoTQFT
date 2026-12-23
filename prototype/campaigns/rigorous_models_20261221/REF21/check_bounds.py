"""Independent-set polynomials (G first), slack comparisons and torus orbits."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from check_returns import mat, eliminate, dot, network, moments
from math import isqrt


def subset(s, mask):
    return [p for n, p in enumerate(s) if mask >> n & 1]


def vacancy(k, w, g):
    vertices = [(a, b) for b in range(k+1) for a in range(2)]
    squares = [(a, b) for a in (-1, 0, 1) for b in range(k)]+[(0, -1), (0, k)]
    neighbors = {p: {q for q in squares if sum(abs(a-b) for a, b in zip(p, q)) <= 1}
                 for p in squares}

    @lru_cache(None)
    def count(S):
        if not S:
            return F(1)
        p = min(S)
        return count(S-{p})+w*count(S-neighbors[p])

    z = 0
    for mask in range(1 << len(vertices)):
        G = subset(vertices, mask)
        allowed = frozenset((a, b) for a, b in squares if all(
            i-a not in (0, 1) or j-b not in (0, 1) for i, j in G))
        z += g**len(G)*count(allowed)
    return 1/z


def radical_bracket(y):
    """A pair of rational bounds, certified by squaring."""
    n = 10**7
    a = isqrt((y*n*n)//1)
    lo, hi = F(a, n), F(a+1, n)
    assert lo**2 <= y < hi**2
    return lo, hi


def aggregate(j, S, u, r, c, E, g, vacancy_bound):
    # Ratios oriented so >1 means strict slack against the actual targets.
    a, b = radical_bracket(F(20))
    delta = 6-b, 6-a
    h = F(10, 25*E)
    for p in [vacancy_bound, vacancy(3, dot(r, r)/25, g)]:
        lo, hi = radical_bracket(4*p*(1-p)*h*(1-h))
        middle = p*(1-h)+(1-p)*h
        low, high = E*c*delta[0]*(middle-hi), E*c*delta[1]*(middle-lo)
        assert 1 < low < high
        print('loss ratio inside rational bracket, units 1/10000', low*10000//1, high*10000//1+1)
    cap = F(1, 38 if j == 449 else 22)
    xlo, xhi = [cap*10000/(d*r[1]*r[5]) for d in reversed(delta)]
    assert xlo//1 == xhi//1 and xlo > xlo//1
    print('upper cap / trial bound, 1/10000, floor', xlo//1)
    _, w1, w2 = moments(S, u)
    g12 = sum(y*y+2*y**3 for y in (F(10, 9), F(10, 49)))
    print('1 / worst contraction, 1/10000, floor', 250000//(4*(w1+w2)+5*g12))


def compare(j):
    S, u = mat(j)
    core, ports = mat(min(j, 450))
    r = eliminate(S, 0, u)[0]
    z = (5*dot(u, r)+4*F(6, 5))/25
    c = network(core, ports, z)
    if j == 449:
        w, p, q, l, D, E = F(1, 80), F(127, 200), F(589, 1000), F(796, 1000), 320, 360
        assert network(core, ports, F(8, 25))*D < 1
    else:
        w, p, q, l, D, E = F(3, 200), F(31, 50), F(574, 1000), F(786, 1000), 175, 200
    print(j)
    g = F(26, 625)
    probs = [vacancy(k, w, g) for k in (1, 2, 3)]+[1/((1+w)**4*(1+g)**5)]
    print('vacancy probabilities W1,W2,W3,G', *probs)
    assert min(probs) > p
    assert p*F(499, 500) > l**2 and (1-p)/500 < F(28, 1000)**2
    assert (l-F(28, 1000))**2 > q
    d = F(1527, 1000)
    assert (6-d)**2 > 20 > (6-F(153, 100))**2
    assert 8-4*F(3, 2) > F(153, 100)
    margin = q*d/D-F(1, E)
    print('cW above proposed by relative amount in (floor, floor+1) millionths',
          (10**6*(D*c-1))//1)
    print('final excess, raw and relative', margin, E*margin)
    print('cW and relative margin using exact cW in millionths, floored',
          10**6*c//1, (10**6*(q*d*c*E-1))//1)
    assert margin > 0 and c*D > 1
    aggregate(j, S, u, r, c, E, g, probs[2])


group = list(product(range(4), (1, -1)))


def mul(x, y):
    j, s = x
    k, t = y
    return (j+s*k) % 4, s*t


def inv(x):
    j, s = x
    return (-s*j) % 4, s


def conj(x, y):
    return mul(mul(x, y), inv(x))


def count_orbits():
    pairs = Counter()
    orbits = set()
    for x, y in product(group, repeat=2):
        if mul(x, y) != mul(y, x):
            continue
        pairs[x[1], y[1]] += 1
        orbits.add(min((conj(g, x), conj(g, y)) for g in group))
    classes = Counter((x[1], y[1]) for x, y in orbits)
    assert sorted(classes.values()) == [4, 4, 4, 10] and sum(pairs.values()) == 40
    print('commuting pairs', pairs, 'orbits', classes)


def category_keys():
    import json
    from pathlib import Path
    base = Path('../C/results/r3')
    parent = json.loads((base/'d4_parent.json').read_bytes())
    labels = {p: 'g'+str(p[0]+4*int(p[1] < 0)) for p in group}
    assert {tuple(t) for t in parent['N']} == {
        (labels[x], labels[y], labels[mul(x, y)], 1) for x, y in product(group, repeat=2)}
    assert len(parent['F']) == 343 and all(z == {'rat': [1, 1]} for z in parent['F'].values())
    data = json.loads((base/'d4_nfr.json').read_bytes())
    assert data['conductor'] == 8
    labels = data['labels']
    # Positive integral dimensions from the simple labels, checked against N.
    dim = {i: (1 if i[1] in '02' and i[-1] != '4' else 2) for i in labels}
    assert sum(a*a for a in dim.values()) == 64
    fusion = {(a, b): set() for a, b in product(labels, repeat=2)}
    for a, b, c, n in data['N']:
        assert n == 1 and c not in fusion[a, b]
        fusion[a, b].add(c)
    for (a, b), cs in fusion.items():
        assert dim[a]*dim[b] == sum(dim[c] for c in cs)
    Fkeys = Counter((a, b, c, d) for (a, b), ts in fusion.items() for t in ts
                    for c in labels for d in fusion[t, c])
    assert len(data['F']) == len(Fkeys)
    for block in data['F']:
        n = Fkeys.pop(tuple(block['objects']))
        assert len(block['matrix']) == n and all(len(row) == n for row in block['matrix'])
    roots = (('1',), ('0', '0', '1'), ('-1',), ('0', '0', '-1'))
    R = {tuple(row['objects']): roots.index(tuple(row['matrix'][0][0])) for row in data['R']}
    assert len(R) == len(data['R']) and set(R) == {
        (a, b, c) for (a, b), cs in fusion.items() for c in cs}
    twists = {}
    for a in labels:
        # weighted trace in Z[i] as four integer bins
        w = [0]*4
        for c in fusion[a, a]:
            w[R[a, a, c]] += dim[c]
        v = w[0]-w[2], w[1]-w[3]
        d = dim[a]
        twists[a] = [(d, 0), (0, d), (-d, 0), (0, -d)].index(v)
    assert all((k+R[b, a, c]+twists[a]+twists[b]-twists[c]) % 4 == 0
               for (a, b, c), k in R.items())
    print('F and R block counts', len(data['F']), len(R), 'twist exponents', Counter(twists.values()))


if __name__ == '__main__':
    for j in (449, 450, 451):
        compare(j)
    count_orbits()
    category_keys()
