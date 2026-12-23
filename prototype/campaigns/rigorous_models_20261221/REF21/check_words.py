"""Exact integer checks from (3). Clock exponents are in order Z0,X1,Z2,X3."""
from itertools import product
from collections import Counter

sig = (1, -1)
one = (0,)*4
vac = (0,)*3


def power(k, n):
    return tuple(n % 4 if j == k else 0 for j in range(4))


def combine(q, r, s=1):
    return tuple((a+s*b) % 4 for a, b in zip(q, r))


def graph(model, a, b, c):
    pair = model == 449
    blocked = model in (449, 450)
    words = list(product((0, *sig, 'e'), (0, *sig, 'e'),
                         (0, *sig, 'f') if pair else (0, *sig)))

    def bad(w):
        A, B, C = w
        ends = set()
        if A in sig and A != a:
            ends.add(0)
        if B in sig and B != c:
            ends.add(1)
        if C in sig and C != a*b:
            ends.add(2)
        if C and not w[1 if pair and C in sig else 0]:
            ends.update((1 if pair and C in sig else 0, 2))
        if blocked and A and B:
            ends.update((0, 1))
        return ends

    adj = {w: [] for w in words}

    def line(old, new, q=one, kind='J'):
        touch = {i for i in range(3) if old[i] != new[i]}
        for u in words:
            if any(u[i] != old[i] for i in touch):
                continue
            v = tuple(new[i] if i in touch else u[i] for i in range(3))
            if touch & (bad(u) | bad(v)):
                continue
            assert bad(u) == bad(v)
            adj[u].append((v, q, kind))
            adj[v].append((u, combine(one, q, -1), kind))

    line(('e', 0, 0), (0, 'e', 0), kind='exchange')
    if pair:
        line((0, 0, 'f'), vac, power(1, 1))
    for s in sig:
        line((s, 0, 0), ('e', 0, 0), power(0, s))
        line((0, 'e', 0), (0, s, 0), power(2, -s))
        if pair:
            line(vac, (0, 0, s), power(3, -s))
            line(vac, (s, 0, 'f'), kind='t')
        else:
            line((0, 0, s), vac, power(3, -s))
            line(vac, (0, s, 0), power(1, -1), 't')
        for h in sig:
            line(vac, (0, s, h) if pair else (s, 0, h), kind='t')

    # Recover the transport potentials without using the table of frames.
    frame = {vac: one}
    stack = [vac]
    while stack:
        u = stack.pop()
        for v, q, kind in adj[u]:
            if kind == 'exchange':
                continue
            val = combine(q, frame[u])
            if v not in frame:
                frame[v] = val
                stack.append(v)
            assert frame[v] == val
    assert set(frame) == {w for w in words if not bad(w)}
    residual = []
    for u in frame:
        for v, q, kind in adj[u]:
            r = combine(combine(q, frame[u]), frame[v], -1)
            if r != one:
                residual.append((u, v, r, kind))
    W = tuple(z % 4 for z in (a, 1, -c, -a*b))
    assert len(residual) == 2
    assert (('e', 0, 0), (0, 'e', 0), W, 'exchange') in residual
    A = [(i, 0, h) for h in (0, 'f' if pair else a*b) for i in (a, 'e')]
    B = [(0, i, h) for h in ((0, a*b) if pair else (0,)) for i in (c, 'e')]
    both = [] if blocked else [(i, k, h) for i, _, h in A for _, k, _ in B]
    for i, k, h in both:
        assert frame[i, k, h] == combine(frame[i, 0, h], frame[0, k, 0])
    order = A+B+both
    assert set(order) == set(frame)-{vac}
    assert all(len({v for v, *_ in adj[u]}) == len(adj[u]) for u in frame)
    cost = lambda w: 3*bool(w[0])+3*bool(w[1])+bool(w[2])
    margins = Counter(5*cost(w) - sum(1 if k == 't' else 5 for _, _, k in adj[w])
                      for w in words if bad(w))
    # Encode occupied and source edges in units J/5 at the ceiling.
    def weight(u, v):
        return sum(1 if k == 't' else 5 for target, _, k in adj[u] if target == v)
    S5 = [[5*cost(u) if u == v else -weight(u, v) for v in order] for u in order]
    src = [weight(vac, u) for u in order]
    return S5, src, margins, [frame[u] for u in order], len(A)


def main():
    for model in (449, 450, 451, 452):
        total = Counter()
        mat, src, _, fr, a_len = graph(model, 1, 1, 1)
        for signs in product(sig, repeat=3):
            m, s, margins, _, _ = graph(model, *signs)
            assert (mat, src) == (m, s)
            total.update(margins)
        edge_count = sum(src)+sum(x < 0 for row in mat for x in row)//2
        print(model, 'legal', 1+len(src), 'links', edge_count, 'illegal', sum(total.values()),
              'min in fifths', min(total), 'multiplicity', total[min(total)])
        print('frames +++', fr)
        print('source', src, 'occupied matrix in fifths')
        for row in mat:
            print(*row)
    print('All sign triples give the stated residual W on A2 -> B2 only.')


if __name__ == '__main__':
    main()
