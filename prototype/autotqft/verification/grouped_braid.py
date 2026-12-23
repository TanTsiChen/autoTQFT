"""Finite checks for replacing a computational anyon by a group of anyons.

The caller proves the register rule on the same coordinates, and, when used,
the fermion centralizer. These fusion calculations alone never certify gates.
See docs/design/exact-braid-capability.md for the two preparation arguments.
"""
from fractions import Fraction
from itertools import product

from autotqft.verification.braid_capability import require


def _duals(cat):
    result = {}
    for x in cat.labels:
        candidates = [(y, cat.n(x, y, cat.unit)) for y in cat.labels if cat.n(x, y, cat.unit)]
        require(len(candidates) == 1 and candidates[0][1] == 1, 'unique vacuum-pair channel required')
        result[x] = candidates[0][0]
    require(all(result[result[x]] == x for x in cat.labels), 'dual labels must be involutive')
    return result


def _first_powers(cat, r, targets):
    """Count paths, retaining one witness at the first occurrence of each target.

    A first visit in the fusion graph of r is a shortest path. Its predecessors
    must also lie on shortest paths. Only propagate a vertex at its first visit.
    """
    # scientific-ref:Naidu_Rowell_braid_subobjects@0903_4157v4
    seen = {cat.unit}
    layer = {cat.unit: (1, [])}
    found = {}
    while layer:
        following = {}
        for x, (count, path) in layer.items():
            for y in cat.labels:
                n = cat.n(x, r, y)
                if n and y not in seen:
                    if y not in following:
                        following[y] = (0, path + [y])
                    old, witness = following[y]
                    following[y] = (old + count * n, witness)
        for y in targets:
            if y in following:
                count, path = following[y]
                found[y] = {'copies': len(path), 'multiplicity': count, 'path': path}
        seen.update(following)
        layer = following
    return found, seen


def _partners(cat, structure):
    """Only the joined caller may supply the centralizer derived from braiding."""
    if structure is None:
        return {}
    h = structure['fermion']
    sector = set(structure['sector_labels'])
    require(cat.unit in sector and h in sector and sector <= set(cat.labels),
            'invalid fermion centralizer')
    partners = {}
    for x in sector:
        ys = [(y, cat.n(h, x, y)) for y in cat.labels if cat.n(h, x, y)]
        require(len(ys) == 1 and ys[0][1] == 1 and ys[0][0] in sector, 'invalid fermion action')
        partners[x] = ys[0][0]
    require(all(x != y and partners[y] == x for x, y in partners.items()),
            'free fermion action required')
    return partners


def _dimension_bounds(cat):
    """Bracket d(x) by row ratios of N_x on a strictly positive test vector.

    The sum of the fusion matrices has strictly positive entries. Two
    applications sharpen the bounds. No convergence assumption is needed.
    """
    vector = dict.fromkeys(cat.labels, 1)
    for _ in range(2):
        image = dict.fromkeys(cat.labels, 0)
        for (x, y, z), n in cat.N.items():
            image[y] += n * vector[z]
        vector = image
    products = {x: dict.fromkeys(cat.labels, 0) for x in cat.labels}
    for (x, y, z), n in cat.N.items():
        products[x][y] += n * vector[z]
    bounds = {}
    for x, rows in products.items():
        require(all(rows.values()), 'empty tensor product in the supplied fusion rules')
        ratios = [Fraction(v, vector[y]) for y, v in rows.items()]
        bounds[x] = min(ratios), max(ratios)
    return bounds


def _lower_bound(probability):
    require(0 < probability <= 1, 'invalid success probability bound')
    return [probability.numerator, probability.denominator]


def _readout(cat, b, c, levels, partners, dual):
    """Check the actual charge paths for every unresolved attachment of h.

    Dualization reverses the tree. The measured pair is then the last two
    groups. The three labels in levels are already in logical order.
    """
    def orbit(x):
        return [x, partners[x]] if partners else [x]

    def attach(x, bit):
        return partners[x] if bit else x

    outcomes = [orbit(e) for e in levels]
    if len(set().union(*outcomes)) != sum(map(len, outcomes)):
        return {'status': 'unresolved', 'reason': 'logical charge readings overlap'}
    hidden = []
    for bits in product(range(len(orbit(b))), repeat=3):
        x, y, z = [attach(b, bit) for bit in bits]
        pair_bit = bits[1] ^ (bits[2] if dual else bits[0])
        total = attach(c, sum(bits) % 2)
        expected = [attach(e, pair_bit) for e in levels]
        for t in orbit(c):
            paths = {}
            for e in cat.labels:
                count = (cat.n(y, z, e) * cat.n(x, e, t) if dual
                         else cat.n(x, y, e) * cat.n(e, z, t))
                if count:
                    paths[e] = count
            if paths != (dict.fromkeys(expected, 1) if t == total else {}):
                return {'status': 'unresolved', 'reason': 'ambiguous or missing logical fusion path',
                        'groups': [x, y, z], 'total': t}
        hidden.append({'groups': [x, y, z], 'total': total, 'intermediates': expected})
    return {'status': 'checked', 'dual_tree': dual, 'group_readout': orbit(b),
            'measure_pair': [2, 3] if dual else [1, 2], 'logical_readout': outcomes,
            'total_readout': orbit(c), 'hidden_paths': hidden}


def _preparation(found, readouts):
    # scientific-ref:Bonderson_pair_measurement@2102_05677v2
    # Choose a single orientation for every group. Tie-break in favour of a.
    best = None
    for index, readout in enumerate(readouts):
        if readout['status'] != 'checked':
            continue
        allowed = readout['group_readout']
        paths = [found[x] for x in allowed if x in found]
        if not paths:
            continue
        k = min(p['copies'] for p in paths)
        if best is not None and best['copies'] <= k:
            continue
        # At the first hit of the orbit, any contributing label is itself
        # reached for the first time. Sum over ALL copies of each charge.
        counts = [[x, found[x]['multiplicity']] for x in allowed
                  if x in found and found[x]['copies'] == k]
        best = {'status': 'checked', 'readout_index': index, 'copies': k,
                'group_multiplicities': counts,
                'accepted_multiplicity': sum(count for _, count in counts)}
    if best is None:
        return {'status': 'unresolved', 'reason': 'no supported preparation and readout for this source'}
    return best


def _coverage(rows, key):
    unresolved = [r['source'] for r in rows if r[key]['status'] != 'checked']
    return {'checked': len(rows) - len(unresolved), 'unresolved': unresolved}


def check(cat, a, c, *, structure=None):
    """Derive both constructions from N under the paired SU(3) register theorem.

    No supplied source set, multiplicities, paths or coverage count is used.
    Without admitted fermionic structure this tests exact charges only.
    """
    require(all(type(x) in (str, int) and x in cat.labels for x in (a, c)),
            'computational labels must belong to the category')
    duals = _duals(cat)
    require(duals[c] == c, 'the triple charge must be self-dual')
    basis, _ = cat.triple_bases(a, a, a, c)
    levels = [e for e, _, _ in basis]
    require(len(levels) == len(set(levels)) == 3, 'three distinct logical charge paths required')
    partners = _partners(cat, structure)
    require(not partners or all(x in partners for x in [a, duals[a], c, *levels]),
            'encoding leaves the fermion centralizer')

    readouts = [_readout(cat, a, c, levels, partners, False)]
    if duals[a] != a:
        readouts.append(_readout(cat, duals[a], c, [duals[x] for x in levels], partners, True))
    return _sources(cat, a, c, 3, duals, partners, readouts, 'grouped_qutrit_v1')


def check_fibonacci(cat, a):
    """Four groups of Fibonacci charge with vacuum total, after full F/R admission."""
    duals = _duals(cat)
    require(type(a) in (str, int) and a in duals and a != cat.unit and duals[a] == a,
            'self-dual Fibonacci charge required')
    levels = [cat.unit, a]
    require([cat.n(a, a, x) for x in cat.labels] == [int(x in levels) for x in cat.labels],
            'Fibonacci charge must square to vacuum plus itself')
    # At vacuum total the second pair must be dual to the first. Both
    # outcomes are self-dual and all three fusion vertices are simple.
    paths = [{'groups': [a]*4, 'total': cat.unit, 'intermediates': levels}]
    readout = {'status': 'checked', 'dual_tree': False, 'group_readout': [a],
               'measure_pair': [1, 2], 'logical_readout': [[x] for x in levels],
               'total_readout': [cat.unit], 'hidden_paths': paths}
    return _sources(cat, a, cat.unit, 4, duals, {}, [readout], 'grouped_fibonacci_v1')


def _sources(cat, a, c, size, duals, partners, readouts, rule):
    targets = {a, duals[a]}
    if partners:
        targets.update([partners[a], partners[duals[a]]])

    bounds = _dimension_bounds(cat)
    per_level = bounds[c][0] / bounds[a][1]**size
    rows = []
    invertible = []
    for r in cat.labels:
        if sum(cat.n(r, duals[r], y) for y in cat.labels) == 1:
            invertible.append(r)
            continue
        found, seen = _first_powers(cat, r, targets)
        if r in partners:
            require(seen <= partners.keys() and duals[r] in partners, 'source leaves the fermionic sector')
        fixed = {'status': 'unresolved', 'reason': 'a is absent from all positive powers'}
        if a in found:
            fixed = {'status': 'checked', **found[a], 'mobile_per_block': size*found[a]['copies']}
        pairs = _preparation(found, readouts)
        if pairs['status'] == 'checked':
            pairs['mobile_per_block'] = size*pairs['copies']
            group = pairs['accepted_multiplicity'] * bounds[a][0] / bounds[r][1]**pairs['copies']
            pairs['group_probability_lower_bound'] = _lower_bound(group)
            # Fresh independent groups. Success also requires the specified
            # logical level and block total. Retrying groups separately is allowed.
            pairs['one_trial_per_level_lower_bound'] = _lower_bound(group**size * per_level)
        rows.append({'source': r, 'antiparticle': duals[r],
                     'generated_types': [x for x in cat.labels if x in seen],
                     'fixed_channel': fixed, 'vacuum_pairs': pairs})

    def coverage(selected):
        return {'noninvertible_sources': [r['source'] for r in selected],
                'fixed_channel': _coverage(selected, 'fixed_channel'),
                'vacuum_pairs': _coverage(selected, 'vacuum_pairs')}

    result = {
        'rule': rule, 'computational_anyon': a, 'block_charge': c, 'block_size': size,
        'invertible_types': invertible, 'ambient': coverage(rows), 'sources': rows,
        'fixed_channel': {
            'preparation': 'split each a along the same left-associated path with vertex indices zero',
            'assumptions': ['original register preparation', 'selection of the displayed splitting channels',
                            'collective readout of the first two groups'],
            'gates': 'untwisted exchanges of entire groups'},
        'vacuum_pairs': {
            'assumptions': ['normalized nested vacuum pairs of source and antiparticle',
                            'ideal collective charge projections on groups, the indicated pair and the whole block',
                            'storage of successes, retries before gates and isolation of unused partners'],
            'charge_resolution': 'modulo fermion attachment' if partners else 'exact',
            'group_success': 'accepted_multiplicity * d(a) / d(source)^copies',
            'given_groups_success_per_logical_level': 'd(block_charge) / d(a)^block_size',
            'given_groups_per_level_lower_bound': _lower_bound(per_level),
            'readouts': readouts, 'gates': 'pure braids of groups without internal twists'},
        'nonclaims': ['density on the full fusion space of the source',
                      'implementation using only binary vacuum tests', 'microscopic operation availability']}
    if partners:
        result['fermionic'] = coverage([r for r in rows if r['source'] in partners])
        result['fermionic']['parity'] = 'even including all partners'
    return result
