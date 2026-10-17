"""Exact conjugacy invariant of elementary abelian permutation actions.

An action is the multiset of its orbit stabilizers, up to a common GL(b,2)
change of basis. This distinguishes equal orbit-size lists when necessary.
"""
from functools import lru_cache
from binary import basis, combine


@lru_cache(None)
def linear_changes(b):
    def visit(columns):
        if len(columns) == b:
            yield tuple(combine(x, columns) for x in range(1 << b))
            return
        for v in range(1, 1 << b):
            if len(basis(columns+[v])) == len(columns)+1:
                yield from visit(columns+[v])
    return tuple(visit([]))


def elementary_group(generators, degree):
    group = [tuple(range(degree))]
    for p in generators:
        p = tuple(p)
        if p not in group:
            group += [tuple(p[q[i]] for i in range(degree)) for q in list(group)]
    assert len(set(group)) == len(group)
    return group


@lru_cache(None)
def action_signature(group):
    group = elementary_group(sorted(group), len(group[0]))
    b = len(group).bit_length()-1
    remaining = set(range(len(group[0])))
    stabilizers = []
    while remaining:
        i = min(remaining)
        remaining -= {p[i] for p in group}
        stabilizers.append(tuple(j for j, p in enumerate(group) if p[i] == i))
    return (b, min(tuple(sorted(sum(1 << change[j] for j in h) for h in stabilizers))
                   for change in linear_changes(b)))
