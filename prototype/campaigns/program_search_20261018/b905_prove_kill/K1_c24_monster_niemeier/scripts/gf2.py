"""Small, exact binary linear/quadratic-space routines, using integer rows."""
def basis(rows):
    piv = {}
    for row in rows:
        row = int(row)
        while row:
            p = row.bit_length() - 1
            if p in piv:
                row ^= piv[p]
            else:
                piv[p] = row
                break
    for p in sorted(piv):
        for k in piv:
            if k > p and (piv[k] >> p) & 1:
                piv[k] ^= piv[p]
    return tuple(piv[p] for p in sorted(piv, reverse=True))

def reduce(row, rows):
    for v in rows:
        if (row >> (v.bit_length()-1)) & 1:
            row ^= v
    return row

def span(rows):
    out = [0]
    for v in rows:
        out += [x ^ v for x in out]
    return out

def combine(mask, rows):
    out = 0
    while mask:
        bit = mask & -mask
        out ^= int(rows[bit.bit_length()-1])
        mask ^= bit
    return out

def nullspace(rows, n):
    rr = basis(rows)
    pivots = {v.bit_length()-1 for v in rr}
    out = []
    for j in range(n):
        if j not in pivots:
            v = 1 << j
            for row in reversed(rr):
                p = row.bit_length()-1
                if (row & v).bit_count() & 1:
                    v ^= 1 << p
            out.append(v)
    assert all((x & row).bit_count() % 2 == 0 for x in out for row in rr)
    return out

def fixed_space(matrices, n=24):
    equations = []
    for mat in matrices:
        for j in range(n):
            equations.append(sum((((int(mat[i]) >> j) & 1) ^ (i == j)) << i for i in range(n)))
    return nullspace(equations, n)

def quadratic_data(vectors, q):
    """Exact maximal totally singular dimension, including defective radicals.

    Gram-Schmidt produces symplectic pairs and a radical. A radical on
    which q is nonzero loses one dimension and removes the Arf obstruction.
    """
    work = list(basis(vectors))
    pairs = []
    polar = lambda a,b: q(a ^ b) ^ q(a) ^ q(b)
    while True:
        pair = next(((i,j) for i in range(len(work)) for j in range(i+1,len(work)) if polar(work[i],work[j])), None)
        if pair is None:
            break
        i,j = pair
        a,b = work[i],work[j]
        pairs.append((a,b))
        work = [v ^ (a if polar(v,b) else 0) ^ (b if polar(v,a) else 0)
                for k,v in enumerate(work) if k not in (i,j)]
    nonsingular_radical = any(q(v) for v in work)
    arf = sum(q(a)*q(b) for a,b in pairs) % 2
    witt = len(work)+len(pairs)-(1 if nonsingular_radical else arf)
    return {'dimension': len(vectors), 'polar_rank': 2*len(pairs),
            'radical_dimension': len(work), 'q_nonzero_on_radical': nonsingular_radical,
            'arf_of_symplectic_part': arf, 'max_singular_dimension': witt}

def singular_basis(vectors, q):
    """Construct a maximal singular subspace by exhaustive local Witt steps."""
    work = list(basis(vectors))
    target = quadratic_data(work,q)['max_singular_dimension']
    chosen = []
    while work and len(chosen) < target:
        for a in span(work)[1:]:
            if q(a):
                continue
            polar_row = sum((q(a ^ b)^q(a)^q(b)) << i for i,b in enumerate(work))
            orth = [combine(v,work) for v in nullspace([polar_row],len(work))]
            # Ensure this singular line extends to a maximum (defective case).
            if quadratic_data(orth,q)['max_singular_dimension'] < target-len(chosen):
                continue
            chosen.append(a)
            quotient = basis([a] + orth)
            quotient = [v for v in quotient if reduce(v,basis([a]))]
            work = list(basis([reduce(v,basis([a])) for v in quotient]))
            break
        else:
            raise AssertionError('Witt construction failed')
    assert len(chosen) == target
    assert all(q(v)==0 for v in chosen)
    assert all(q(a^b)==0 for a in chosen for b in chosen)
    return chosen
