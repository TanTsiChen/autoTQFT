"""Small exact binary linear/quadratic algebra; no floating arithmetic."""


def basis(rows):
    pivots = {}
    for row in rows:
        row = int(row)
        while row:
            p = row.bit_length() - 1
            if p in pivots:
                row ^= pivots[p]
            else:
                pivots[p] = row
                break
    return [pivots[p] for p in sorted(pivots, reverse=True)]


def nullspace(rows, width):
    rows = basis(rows)
    pivots = [r.bit_length() - 1 for r in rows]
    result = []
    for f in range(width):
        if f in pivots:
            continue
        v = 1 << f
        for row, p in reversed(list(zip(rows, pivots))):
            if (row & v).bit_count() & 1:
                v ^= 1 << p
        result.append(v)
    assert all((r & v).bit_count() % 2 == 0 for r in rows for v in result)
    return result


def span(rows):
    words = [0]
    for row in rows:
        words += [v ^ row for v in words]
    return words


def quadratic_space(vectors, q, b):
    """Witt data and an explicit maximum totally singular basis of a subspace.

    Split the polar form into symplectic planes and a radical. Handle a
    nonzero linear quadratic form on the radical, and pair anisotropic planes.
    """
    work = basis(vectors)
    planes = []
    radical = []
    while work:
        u = work.pop()
        j = next((j for j, v in enumerate(work) if b(u, v)), None)
        if j is None:
            radical.append(u)
            continue
        v = work.pop(j)
        work = [w ^ (u if b(w, v) else 0) ^ (v if b(w, u) else 0) for w in work]
        planes.append((u, v))
    anisotropic_radical = next((v for v in radical if q(v)), None)
    selected = []
    anisotropic_planes = []
    if anisotropic_radical is not None:
        t = anisotropic_radical
        selected += [v ^ (t if q(v) else 0) for v in radical if v != t]
        for u, v in planes:
            selected.append(u ^ (t if q(u) else 0))
        arf = None
    else:
        selected += radical
        for u, v in planes:
            if not q(u):
                selected.append(u)
            elif not q(v):
                selected.append(v)
            else:
                anisotropic_planes.append((u, v))
        for i in range(0, len(anisotropic_planes) - 1, 2):
            u, v = anisotropic_planes[i]
            s, t = anisotropic_planes[i + 1]
            selected += [u ^ s, v ^ t]
        arf = len(anisotropic_planes) % 2
    assert len(basis(selected)) == len(selected)
    assert all(q(v) == 0 for v in selected)
    assert all(b(v, w) == 0 for v in selected for w in selected)
    return dict(dimension=len(vectors), polar_rank=2 * len(planes),
                radical_dimension=len(radical), radical_q_nonzero=anisotropic_radical is not None,
                arf=arf, singular_dimension=len(selected), singular_basis=selected)


def gram_functions(gram):
    size = len(gram)
    rows = [sum((int(gram[i][j]) % 2) << j for j in range(size)) for i in range(size)]
    diagonal = sum(((int(gram[i][i]) // 2) % 2) << i for i in range(size))

    def b(v, w):
        ans = 0
        while v:
            bit = v & -v
            ans ^= (rows[bit.bit_length() - 1] & w).bit_count() & 1
            v ^= bit
        return ans

    def q(v):
        ans = (diagonal & v).bit_count() & 1
        while v:
            bit = v & -v
            v ^= bit
            ans ^= (rows[bit.bit_length() - 1] & v).bit_count() & 1
        return ans

    return q, b
