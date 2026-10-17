"""Exact GF(2) linear algebra; bit i is coordinate i (no floating point)."""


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
    for p in sorted(pivots):
        for k in pivots:
            if k > p and (pivots[k] >> p) & 1:
                pivots[k] ^= pivots[p]
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def span(rows):
    values = [0]
    for v in rows:
        values += [x ^ v for x in values]
    return values


def combine(mask, rows):
    value = 0
    while mask:
        bit = mask & -mask
        value ^= int(rows[bit.bit_length() - 1])
        mask ^= bit
    return value


def nullspace(rows, n):
    echelon = basis(rows)
    pivots = {v.bit_length() - 1 for v in echelon}
    result = []
    for j in range(n):
        if j in pivots:
            continue
        v = 1 << j
        for row in reversed(echelon):
            if (row & v).bit_count() & 1:
                v ^= 1 << (row.bit_length() - 1)
        result.append(v)
    assert all((x & row).bit_count() % 2 == 0 for x in result for row in echelon)
    return result


def fixed_space(matrices, n):
    return nullspace([sum((((int(m[i]) >> j) & 1) ^ (i == j)) << i
                          for i in range(n)) for m in matrices for j in range(n)], n)


def quadratic_profile(vectors, q):
    work = list(basis(vectors))
    dimension = len(work)
    pairs = []
    polar = lambda a, b: q(a ^ b) ^ q(a) ^ q(b)
    while True:
        pair = next(((i, j) for i in range(len(work)) for j in range(i + 1, len(work))
                     if polar(work[i], work[j])), None)
        if pair is None:
            break
        i, j = pair
        a, b = work[i], work[j]
        pairs.append((a, b))
        work = [v ^ (a if polar(v, b) else 0) ^ (b if polar(v, a) else 0)
                for k, v in enumerate(work) if k not in pair]
    defective = any(q(v) for v in work)
    arf = sum(q(a) * q(b) for a, b in pairs) % 2
    return {"dimension": dimension, "polar_rank": 2 * len(pairs),
            "radical_dimension": len(work), "defective": defective,
            "arf": arf, "witt_index": len(work) + len(pairs) - (1 if defective else arf)}
