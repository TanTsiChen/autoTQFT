"""Independent GF(2) linear and quadratic algebra, with integer bit vectors."""


def basis(vectors):
    pivots = {}
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            if p in pivots:
                v ^= pivots[p]
            else:
                for j in sorted(pivots, reverse=True):
                    if v >> j & 1:
                        v ^= pivots[j]
                for j in list(pivots):
                    if pivots[j] >> p & 1:
                        pivots[j] ^= v
                pivots[p] = v
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def reduce(v, rows):
    for r in rows:
        p = r.bit_length() - 1
        if v >> p & 1:
            v ^= r
    return v


def span(rows):
    out = [0]
    for r in rows:
        out += [v ^ r for v in out]
    return out


def kernel(equations, n):
    rows = basis(equations)
    pivots = {r.bit_length() - 1 for r in rows}
    ans = []
    for f in range(n):
        if f not in pivots:
            v = 1 << f
            for r in reversed(rows):
                p = r.bit_length() - 1
                if (r & v).bit_count() & 1:
                    v ^= 1 << p
            ans.append(v)
    assert all((r & v).bit_count() % 2 == 0 for r in rows for v in ans)
    return tuple(ans)


def image(v, rows):
    out = 0
    while v:
        bit = v & -v
        out ^= rows[bit.bit_length() - 1]
        v ^= bit
    return out


def transpose(rows, n):
    return [sum(((r >> j) & 1) << i for i, r in enumerate(rows))
            for j in range(n)]


def fixed_space(matrices, n=24):
    equations = []
    for a in matrices:
        equations.extend(transpose([r ^ (1 << i) for i, r in enumerate(a)], n))
    return kernel(equations, n)


def coordinates(v, rows):
    pivots = {}
    for i, r in enumerate(rows):
        t = 1 << i
        while r:
            p = r.bit_length() - 1
            if p in pivots:
                old, c = pivots[p]
                r ^= old
                t ^= c
            else:
                pivots[p] = (r, t)
                break
        assert r, 'dependent coordinate basis'
    c = 0
    while v:
        p = v.bit_length() - 1
        r, t = pivots[p]
        v ^= r
        c ^= t
    return c


class Quadratic:
    def __init__(self, gram):
        self.n = len(gram)
        self.diagonal = sum(((gram[i][i] // 2) & 1) << i for i in range(self.n))
        self.lower = [sum((gram[i][j] & 1) << j for j in range(i))
                      for i in range(self.n)]
        self.polar = [sum((gram[i][j] & 1) << j for j in range(self.n))
                      for i in range(self.n)]

    def q(self, v):
        out = (v & self.diagonal).bit_count()
        x = v
        while x:
            bit = x & -x
            out += (v & self.lower[bit.bit_length() - 1]).bit_count()
            x ^= bit
        return out & 1

    def b(self, u, v):
        return (image(u, self.polar) & v).bit_count() & 1

    def index(self, vectors):
        work = list(basis(vectors))
        h = arf = 0
        radical = []
        while work:
            u = work.pop()
            j = next((j for j, v in enumerate(work) if self.b(u, v)), None)
            if j is None:
                radical.append(u)
                continue
            v = work.pop(j)
            h += 1
            arf ^= self.q(u) & self.q(v)
            work = [x ^ (u if self.b(x, v) else 0)
                      ^ (v if self.b(x, u) else 0) for x in work]
        defective = any(self.q(r) for r in radical)
        d = len(radical)
        w = h + d - (1 if defective else arf)
        return dict(dimension=2*h+d, polar_rank=2*h, radical_dimension=d,
                    radical_nonsingular=defective, arf=arf, w=w)
