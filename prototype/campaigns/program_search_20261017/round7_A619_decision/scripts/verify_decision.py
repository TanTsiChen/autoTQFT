"""Independent certificate checks for A619 (does not import the constructor).

The main upper bound is checked using centralizer Sylow obstructions, without
assuming equality between the sets of class sizes and double dimensions:
  * a fixed R coordinate is a normal abelian Sylow subgroup;
  * the centralizer's q-Sylow is normal abelian;
  * C_i is central in the centralizer whenever N_i is moved.
Ito's theorem excludes these primes from character degrees. Thus only moved
R primes, q if N is moved, fixed-coordinate C primes, and 2 can occur.
"""
from collections import Counter
from itertools import product
from math import gcd, prod
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def trial_prime(n):
    return n >= 2 and all(n % d for d in range(2, int(n**0.5) + 1))


def check_certificate(record):
    cert = record['q_certificate']
    n, F = cert['q'], cert['F']
    factors = {int(r): e for r, e in cert['factors'].items()}
    assert all(trial_prime(r) for r in factors)
    assert prod(r**e for r, e in factors.items()) == F
    assert (n - 1) % F == 0 and F * F > n
    for r in factors:
        a = cert['witnesses'][str(r)]
        assert pow(a, n - 1, n) == 1
        assert gcd(pow(a, (n - 1) // r, n) - 1, n) == 1
    # Pocklington's theorem proves n prime, with no probabilistic assumption.
    g = cert['scalar_generator']
    assert pow(g, F, n) == 1
    assert all(pow(g, F // r, n) != 1 for r in factors)
    primes = [r for block in record['R_prime_blocks'] for r in block] + record['C_primes']
    assert all(trial_prime(r) for r in primes)
    assert len(set([2, n, *primes])) == record['rho_count']
    return {'q_primality': 'proved by verified Pocklington certificate',
            'scalar_generator_exact_order': F}


def kernels(record):
    m = record['A_modulus']
    points = list(product(range(m), repeat=record['rank']))
    # Construct every surjective homomorphism independently, then identify
    # kernels as literal subsets of A. No normalized-covector formula is used.
    found = set()
    for coeff in points:
        vals = [sum(c*x for c, x in zip(coeff, a)) % m for a in points]
        if len(set(vals)) == m:
            found.add(tuple(i for i, v in enumerate(vals) if v == 0))
    given = {tuple(i for i, a in enumerate(points) if
                   sum(c*x for c, x in zip(coeff, a)) % m == 0)
             for coeff in record['N_covectors']}
    assert found == given and len(found) == record['gamma']
    return points


def verify_small(record):
    points = kernels(record)
    gamma = record['gamma']
    m = record['A_modulus']
    best = 0
    histogram = Counter()
    per_order = {}
    for a in points:
        moved_r = sum(len(block) for ell, block in zip(record['R_covectors'], record['R_prime_blocks'])
                      if sum(c*x for c, x in zip(ell, a)) % 2)
        fixed_at_c0 = sum(1 << k for k, u in enumerate(record['N_covectors'])
                          if sum(c*x for c, x in zip(u, a)) % m == 0)
        for c_nonzero in range(1 << gamma):
            fixed = (fixed_at_c0 & ~c_nonzero).bit_count()
            # This is a Sylow-based upper bound on every mixed dimension.
            upper = moved_r + (fixed < gamma) + fixed + 1
            histogram[upper] += 1
            best = max(best, upper)
        order = max(m // gcd(m, x) for x in a)
        pair = (moved_r, fixed_at_c0.bit_count())
        per_order.setdefault(order, set()).add(pair)
    assert len(points) * 2**gamma == sum(histogram.values()) == 262144
    assert best == record['sigma_double'] == 13
    # Independent lower bound: b with every coordinate 1 has trivial H
    # stabilizer, since all coordinate kernels intersect trivially.
    common = [a for a in points if all(sum(c*x for c, x in zip(u, a)) % m == 0
                                      for u in record['N_covectors'])]
    assert common == [(0, 0)]
    dim = m**record['rank'] * prod(record['C_primes'])
    assert dim == record['maximizing_class_witness']['dimension']
    assert len(set([2, *record['C_primes']])) == 13
    return dict(complement_zero_patterns_checked=sum(histogram.values()),
                maximum_upper_bound=best, witness_dimension=dim,
                upper_bound_histogram=dict(sorted(histogram.items())),
                by_A_element_order={str(k): sorted(v) for k, v in sorted(per_order.items())})


def verify_literal(record):
    points = kernels(record)
    m, gamma = record['A_modulus'], record['gamma']
    rows = []
    best = 0
    for a in points:
        moved = sum(len(block) for u, block in zip(record['R_covectors'], record['R_prime_blocks'])
                    if sum(x*y for x, y in zip(u, a)) % 2)
        f = sum(sum(x*y for x, y in zip(u, a)) % m == 0 for u in record['N_covectors'])
        # C can independently turn off any of the f potentially fixed modules.
        maximum = max(moved + j + (j < gamma) + 1 for j in range(f + 1))
        best = max(best, maximum)
        rows.append((moved, f, maximum))
    assert best == record['sigma_double'] == 114
    assert record['rho_count'] == 289
    witness = record['maximizing_class_witness']
    assert len(witness['dimension_factorization']) == 114
    a = (1, 0, 0)
    fixed_u = [u for u in record['N_covectors'] if u[0] == 0]
    stabilizer = [x for x in points if all(sum(ui*xi for ui, xi in zip(u, x)) % m == 0 for u in fixed_u)]
    assert len(stabilizer) == 8
    moved_r = [r for u, block in zip(record['R_covectors'], record['R_prime_blocks'])
               if u[0] % 2 for r in block]
    fixed_c = [r for u, r in zip(record['N_covectors'], record['C_primes']) if u[0] == 0]
    expected = {2: 6, record['q_certificate']['q']: gamma-len(fixed_c),
                **{r: 1 for r in moved_r+fixed_c}}
    assert {int(p): e for p, e in witness['dimension_factorization'].items()} == expected
    return dict(A_elements_checked=len(points), maximum_upper_bound=best,
                type_counts=[{'moved_R': k[0], 'fixed_N': k[1], 'bound': k[2], 'count': v}
                             for k, v in sorted(Counter(rows).items())])


def brute_toys():
    # Use the supplied exact central commutator-sum character-degree algorithm,
    # without writing bytecode or any other file into read-only inputs/.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / 'inputs' / 'scripts'))
    from exact_groups import Group
    out = []
    examples = [([3, 3, 3], [2, 2], [[2, 1], [1, 2], [2, 2]]),
                ([5, 5], [4, 2], [[2, 1], [2, 4]])]
    for moduli, hmod, action in examples:
        els = list(product(*(range(p) for p in moduli), *(range(n) for n in hmod)))
        index = {e: i for i, e in enumerate(els)}
        bdim = len(moduli)
        def mul(x, y):
            b = [(x[i] + y[i] * prod(pow(action[i][j], x[bdim+j], p)
                                     for j in range(len(hmod)))) % p
                 for i, p in enumerate(moduli)]
            h = [(x[bdim+j] + y[bdim+j]) % n for j, n in enumerate(hmod)]
            return tuple(b+h)
        group = Group('diagonal_test_' + str(len(els)),
                      [[index[mul(x, y)] for y in els] for x in els])
        spectrum = group.double_degrees
        class_sizes = sorted(set(map(len, group.classes)))
        assert sorted(spectrum) == class_sizes
        assert sum(d*d*c for d, c in spectrum.items()) == group.n**2
        out.append(dict(order=group.n, class_sizes=class_sizes, double_spectrum=spectrum,
                        global_dimension=group.n**2))
    return out


if __name__ == '__main__':
    small = json.loads((ROOT / 'results/counterexample.json').read_text())
    literal = json.loads((ROOT / 'results/cd_literal_n3.json').read_text())
    results = {'small_primes': check_certificate(small), 'literal_primes': check_certificate(literal),
               'small_exhaustion': verify_small(small), 'literal_exhaustion': verify_literal(literal),
               'small_group_character_checks': brute_toys()}
    before = json.loads((ROOT / 'results/input_hashes_before.json').read_text())
    after = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in (ROOT / 'inputs').rglob('*') if p.is_file()}
    assert after == before
    results['inputs_unchanged'] = True
    results['status'] = 'all exact checks passed'
    (ROOT / 'results/verification.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps(results, indent=2))
