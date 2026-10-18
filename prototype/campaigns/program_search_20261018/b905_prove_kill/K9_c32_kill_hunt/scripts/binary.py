"""Exact small binary vector spaces and quadratic forms; vectors are integers."""
import numpy as np

def echelon(rows):
    pivots = {}
    for value in rows:
        x = int(value)
        while x:
            i = x.bit_length() - 1
            if i in pivots:
                x ^= pivots[i]
            else:
                pivots[i] = x
                break
    return tuple(pivots[i] for i in sorted(pivots, reverse=True))

def rank(rows):
    return len(echelon(rows))

def nullspace(rows, n):
    rows = echelon(rows)
    pivots = {x.bit_length() - 1 for x in rows}
    result = []
    for j in range(n):
        if j not in pivots:
            x = 1 << j
            for row in reversed(rows):
                if (x & row).bit_count() & 1:
                    x ^= 1 << (row.bit_length() - 1)
            result.append(x)
    return result

def unpack(rows, n):
    rows=list(rows)
    return np.array([[(int(x) >> j) & 1 for j in range(n)] for x in rows],
                    dtype=np.int64).reshape((len(rows), n))

def pack(matrix):
    return [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in matrix]

def span(basis):
    words = [0]
    for x in basis:
        words += [w ^ x for w in words]
    return words

def bilinear(x, y, matrix_rows):
    z = 0
    while x:
        bit = x & -x
        z ^= matrix_rows[bit.bit_length() - 1]
        x ^= bit
    return (z & y).bit_count() & 1

def quadratic_index(gram):
    """Exact maximal q=0 subspace dimension for q(x)=x G x^t/2 mod 2.

    G is an integral even Gram matrix; its mod-2 polar may be degenerate.
    Orthogonalize into symplectic planes and radical. A nonzero linear
    function on the radical cancels any plane's quadratic defect.
    """
    n = len(gram)
    if not n:
        return {'dimension': 0, 'polar_rank': 0, 'radical_linear': False,
                'arf': 0, 'index': 0}
    gram = np.asarray(gram, dtype=np.int64)
    assert np.all(np.diag(gram) % 2 == 0)
    mat = pack(gram)
    def q(x):
        v = unpack([x], n)[0]
        return int(v @ gram @ v // 2) & 1
    remaining = [1 << i for i in range(n)]
    planes = []
    radical = []
    while remaining:
        u = remaining.pop()
        partner = next((i for i,v in enumerate(remaining) if bilinear(u,v,mat)), None)
        if partner is None:
            radical.append(u)
            continue
        v = remaining.pop(partner)
        remaining = [x ^ (u if bilinear(x,v,mat) else 0)
                       ^ (v if bilinear(x,u,mat) else 0) for x in remaining]
        planes.append((u,v))
    h, r = len(planes), len(radical)
    linear = any(q(x) for x in radical)
    arf = sum(q(u)*q(v) for u,v in planes) % 2
    index = h+r-1 if linear else h+r-arf
    return {'dimension': n, 'polar_rank': 2*h, 'radical_linear': linear,
            'arf': None if linear else arf, 'index': index}

def singular_basis(gram):
    """Construct a maximal singular subspace, using exact hyperbolic splitting."""
    gram=np.asarray(gram,dtype=np.int64); n=len(gram); mat=pack(gram)
    def q(x):
        v=unpack([x],n)[0]
        return int(v @ gram @ v//2)&1
    basis=[1<<i for i in range(n)]; chosen=[]
    while True:
        candidates=basis+[x^y for i,x in enumerate(basis) for y in basis[i+1:]]
        u=next((x for x in candidates if not q(x) and
                any(bilinear(x,y,mat) for y in basis)),None)
        if u is None: break
        v=next(y for y in basis if bilinear(u,y,mat))
        if q(v): v^=u
        chosen.append(u)
        basis=list(echelon(x ^ (u if bilinear(x,v,mat) else 0)
                            ^ (v if bilinear(x,u,mat) else 0) for x in basis))
    # Only a radical and possibly an anisotropic plane remain.
    radlocal=nullspace(pack(unpack(basis,n) @ gram @ unpack(basis,n).T),len(basis))
    rad=[int(x) for x in pack((unpack(radlocal,len(basis)) @ unpack(basis,n))%2)]
    linear=[q(x) for x in rad]
    if any(linear):
        j=linear.index(1)
        rad=[x^(rad[j] if linear[i] else 0) for i,x in enumerate(rad) if i!=j]
    chosen+=rad
    result=list(echelon(chosen))
    assert len(result)==quadratic_index(gram)['index']
    assert all(not q(x) for x in result)
    assert all(not bilinear(x,y,mat) for x in result for y in result)
    return result

def solve(rows, rhs, n):
    """One solution, with free variables zero; raises on inconsistency."""
    reduced = echelon([int(x) | ((int(b)&1) << n) for x,b in zip(rows,rhs)])
    # Put the constant below the variable pivots by eliminating explicitly.
    piv = {}
    for x, b in zip(rows, rhs):
        x,b=int(x),int(b)&1
        while x:
            i=x.bit_length()-1
            if i in piv:
                y,c=piv[i]; x^=y; b^=c
            else:
                piv[i]=(x,b); break
        if not x and b:
            raise ValueError('inconsistent binary system')
    result=0
    for i in sorted(piv):
        x,b=piv[i]
        if ((x & result).bit_count() & 1) != b:
            result ^= 1 << i
    return result
