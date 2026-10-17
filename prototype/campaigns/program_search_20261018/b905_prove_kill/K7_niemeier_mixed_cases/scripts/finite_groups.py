"""Finite elementary subgroups and component orbits, adapted from K5."""
def elementary_subgroups(table, orders):
    involutions = [i for i, o in enumerate(orders) if o == 2]
    commuting = {i: {j for j in involutions if table[i, j] == table[j, i]} for i in involutions}
    def visit(gens, elements, candidates):
        yield gens, elements
        last = gens[-1] if gens else -1
        remaining = {h for h in candidates if h > last and h not in elements}
        while remaining:
            h = min(remaining)
            coset = {int(table[h, x]) for x in elements}
            remaining.difference_update(coset)
            if min(coset) != h:
                continue
            yield from visit(gens + [h], elements | coset, candidates & commuting[h])
    yield from visit([], {0}, set(involutions))


def orbit_masks(gens, permutations, degree=24):
    remaining = set(range(degree))
    masks = []
    while remaining:
        orbit = {min(remaining)}
        queue = list(orbit)
        while queue:
            v = queue.pop()
            for g in gens:
                w = permutations[g][v]
                if w not in orbit:
                    orbit.add(w)
                    queue.append(w)
        remaining -= orbit
        masks.append(sum(1 << i for i in orbit))
    return tuple(sorted(masks))


