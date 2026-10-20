"""Independent finite checks for all thirteen mixed four/six-A records.

This verifier does not import the producer.  It reconstructs the glue from
local integral conformal weights, uses common-zero spaces in dimension five
for the strengthened OR lemma, and enumerates permutation actions by their
stabilizers rather than their orbit dual spaces.  The cited compact-group,
master-code, and regular-orbifold theorems remain mathematical inputs.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json
import os


ROOT = Path(__file__).resolve().parents[1]


def echelon(vectors):
    rows = {}
    for value in vectors:
        while value:
            lead = value.bit_length() - 1
            if lead in rows:
                value ^= rows[lead]
            else:
                rows[lead] = value
                break
    return tuple(rows[i] for i in sorted(rows, reverse=True))


def rank(vectors):
    return len(echelon(vectors))


def generated(vectors):
    elements = {0}
    for value in echelon(vectors):
        elements |= {value ^ x for x in tuple(elements)}
    return elements


def parity(value):
    return value.bit_count() & 1


def reindex(value, permutation):
    return sum(((value >> i) & 1) << j for i, j in enumerate(permutation))


def glue_checks(rows):
    outputs = []
    for row in rows:
        a, b = row['a'], row['b']
        total = a + b
        all_a, all_b = (1 << a) - 1, (1 << b) - 1
        epsilon = (a // 2 + b) & 1

        def encode(x, y, vector, spinor):
            return x | (y << a) | (vector << (2 * a)) | (spinor << (2 * a + b))

        def decode(word):
            return (word & all_a, (word >> a) & all_a,
                    (word >> (2 * a)) & all_b, word >> (2 * a + b))

        def local_weight(word):
            x, y, vector, spinor = decode(word)
            return (Fraction(3 * x.bit_count() + y.bit_count(), 4)
                    + sum(Fraction(1) if spinor >> j & 1 else
                          Fraction(1, 2) if vector >> j & 1 else Fraction(0)
                          for j in range(b)))

        # The fixed sector is the even subcode of the individual E8 glue
        # generators.  The unique integral-weight shifted sector generates
        # the other half; the conformal weight selects its parity.
        base = [encode(1 << i, 1 << i, 0, 0) for i in range(a)]
        base += [encode(0, 0, 0, 1 << j) for j in range(b)]
        generators = [base[0] ^ value for value in base[1:]]
        shifts = [encode(x, x ^ all_a, all_b, 0) for x in (0, 1)]
        integral = [word for word in shifts if local_weight(word).denominator == 1]
        assert len(integral) == 1
        generators += integral
        code = generated(generators)
        assert rank(generators) == total and len(code) == 1 << total
        assert code == set(row['glue_words'])
        assert all(local_weight(word).denominator == 1 for word in code)
        minimum = min(local_weight(word) for word in code if word)
        assert minimum >= 2 and minimum == row['minimum_nonzero_coset_weight']

        # Rational discriminant pairings: E7 and A1 have 1/2 modulo Z,
        # D8 vector/spinor pair to 1/2 and pair integrally with themselves.
        decoded_generators = [decode(word) for word in generators]
        annihilator = set()
        for word in range(1 << (2 * total)):
            x, y, vector, spinor = decode(word)
            if all(Fraction((x & X).bit_count() + (y & Y).bit_count()
                            + (vector & S).bit_count() + (spinor & V).bit_count(),
                            2).denominator == 1
                   for X, Y, V, S in decoded_generators):
                annihilator.add(word)
        assert annihilator == code == set(row['central_kernel_words'])
        for word in annihilator:
            exceptional, su2, spin_kernel, volumes = decode(word)
            assert spin_kernel in (0, all_b)
            nu = int(bool(spin_kernel))
            assert exceptional == su2 ^ (all_a * nu)
            assert parity(su2) ^ parity(volumes) == epsilon * nu

        exceptional_centers = [encode(1 << i, 0, 0, 0) for i in range(a)]
        spin_centers = [encode(0, 0, 1 << j, 0) for j in range(b)]
        quantum = encode(0, 0, 0, 1)
        assert all(encode(0, 1 << i, 0, 0) ^ exceptional_centers[i] ^ quantum in code
                   for i in range(a))
        assert all(encode(0, 0, 0, 1 << j) ^ quantum in code for j in range(b))
        relation = 0
        for word in exceptional_centers + spin_centers:
            relation ^= word
        relation ^= quantum * epsilon
        assert relation in code
        assert rank((*generators, *exceptional_centers, *spin_centers, quantum)) == 2 * total
        assert row['residual_center_rank'] == total
        assert row['center_relation_quantum_exponent'] == epsilon

        allowed = []
        tried = 0
        for permutation in permutations(range(a)):
            for flips in range(1 << b):
                tried += 1
                transformed = {encode(x, reindex(y, permutation), vector ^ (spinor & flips), spinor)
                               for x, y, vector, spinor in decoded_generators}
                if transformed <= code:
                    allowed.append((list(permutation), flips))
        assert allowed == [(list(range(a)), 0)]
        assert tried == row['relative_permutation_and_flip_candidates']
        assert [[p, f] for p, f in allowed] == row['relative_permutations_and_flips_allowed']
        outputs.append(dict(a=a, b=b, rational_annihilator_words=len(annihilator),
                            minimum_nonzero_coset_weight=int(minimum),
                            outer_candidates=tried, outer_candidates_allowed=len(allowed),
                            residual_center_rank=total))
    return outputs


def strong_or_checks():
    n = 5
    order = 1 << n
    one = (1 << order) - 1
    linear = {a: sum(parity(a & x) << x for x in range(order)) for a in range(order)}
    # An OR function is the complement of a codimension <= 2 subspace.
    kernels = {one}
    kernels.update(one ^ linear[a] for a in range(1, order))
    kernels.update(one ^ (linear[a] | linear[b])
                   for a, b in combinations(range(1, order), 2))
    functions = {one ^ kernel: kernel for kernel in kernels}
    assert len(functions) == 187
    pairs = {}
    for f, g in combinations(functions, 2):
        pairs.setdefault(f ^ g, set()).update((f, g))
    assert len(pairs) == 13671

    def value(function, vector):
        return (function >> vector) & 1

    def polar(function):
        return [sum((value(function, (1 << i) ^ (1 << j))
                     ^ value(function, 1 << i) ^ value(function, 1 << j)) << j
                    for j in range(n)) for i in range(n)]

    zero_space_cache = {}

    def dimension(mask):
        if mask not in zero_space_cache:
            elements = [x for x in range(order) if mask >> x & 1]
            d = rank(elements)
            assert len(elements) == 1 << d
            zero_space_cache[mask] = d
        return zero_space_cache[mask]

    histogram = Counter()
    subset_checks = 0

    def check_subfamilies(nu, family):
        nonlocal subset_checks
        seq = sorted(family)
        common_zeros = [one] * (1 << len(seq))
        derivative_bases = [()] * (1 << len(seq))
        derivative_bases[0] = (nu,)
        for subset in range(1, 1 << len(seq)):
            bit = subset & -subset
            i = bit.bit_length() - 1
            previous = subset ^ bit
            f = seq[i]
            common_zeros[subset] = common_zeros[previous] & functions[f]
            J = common_zeros[subset]
            J0 = J & (one ^ nu)
            h = n - dimension(J)
            k = dimension(J) - dimension(J0)
            derivative_bases[subset] = echelon((*derivative_bases[previous], one ^ f ^ nu))
            d = len(derivative_bases[subset])
            assert 0 <= k <= 2 and h + k - d <= 2
            histogram[str(h + k - d)] += 1
            subset_checks += 1

    categories = Counter()
    largest_family = Counter()
    linear_identifications = 0
    for nu, family in pairs.items():
        polar_rows = polar(nu)
        polar_rank = rank(polar_rows)
        radical = [x for x in range(order) if all(not parity(x & row) for row in polar_rows)]
        defective = any(value(nu, x) for x in radical)
        if polar_rank == 0:
            category = 'nonzero_linear'
            assert family <= set(linear.values())
            # The linear-part map on span{nu, 1+q+nu} has image containing
            # span{nu,q}.  That image is the complete h+k support space,
            # for every subfamily, so the bound follows without sampling.
            nu_covector = sum(value(nu, 1 << i) << i for i in range(n))
            for f in family:
                f_covector = sum(value(f, 1 << i) << i for i in range(n))
                derivative = one ^ f ^ nu
                derivative_covector = sum((value(derivative, 1 << i) ^ value(derivative, 0)) << i
                                          for i in range(n))
                assert derivative_covector == f_covector ^ nu_covector
                linear_identifications += 1
        elif polar_rank == 4:
            category = 'polar_rank_four'
            assert not defective and len(family) == 2
            check_subfamilies(nu, family)
        else:
            assert polar_rank == 2
            if defective:
                category = 'rank_two_defective'
                assert len(family) == 2
                check_subfamilies(nu, family)
            elif nu.bit_count() == 3 * order // 4:
                category = 'rank_two_anisotropic'
                assert family == {0, nu}
                check_subfamilies(nu, family)
            else:
                category = 'rank_two_hyperbolic'
                assert nu.bit_count() == order // 4
                linear_members = family & set(linear.values())
                assert len(linear_members) == 1
                x_function = next(iter(linear_members))
                choices_y = [f for f in linear.values() if (one ^ x_function) & f == nu]
                assert len(choices_y) == 2
                assert family == {x_function | v for v in linear.values()}
                # All such pairs (x,y) are GL(5,2)-equivalent to the
                # representative checked exhaustively below.
        categories[category] += 1
        largest_family[category] = max(largest_family[category], len(family))
    representative = (one ^ linear[1]) & linear[2]
    assert len(pairs[representative]) == 16
    check_subfamilies(representative, pairs[representative])
    assert len(categories) == 5
    return dict(ambient_dimension=n, OR_functions=len(functions), nonzero_pair_differences=len(pairs),
                difference_types=dict(categories), largest_family_by_type=dict(largest_family),
                exact_subfamilies_checked=subset_checks, hyperbolic_subfamilies_checked=65535,
                linear_rank_projection_identities=linear_identifications,
                h_plus_k_minus_d_histogram=dict(histogram),
                maximum_h_plus_k_minus_d=max(map(int, histogram)))


def partitions(n, minimum=1):
    if not n:
        yield ()
    for size in (1, 2, 4, 8):
        if minimum <= size <= n:
            for rest in partitions(n - size, size):
                yield (size,) + rest


def rref_subspaces(p, dimension):
    """Enumerate subspaces by reduced echelon matrices, not closure growth."""
    output = []
    for pivots in combinations(range(p), dimension):
        free = [(row, column) for row, pivot in enumerate(pivots)
                for column in range(pivot + 1, p) if column not in pivots]
        for assignment in range(1 << len(free)):
            rows = [1 << pivot for pivot in pivots]
            for bit, (row, column) in enumerate(free):
                if assignment >> bit & 1:
                    rows[row] |= 1 << column
            output.append(frozenset(generated(rows)))
    assert len(set(output)) == len(output)
    return output


def orbit_action(stabilizer, p):
    remaining = set(range(1 << p))
    cosets = []
    while remaining:
        representative = min(remaining)
        coset = {representative ^ x for x in stabilizer}
        cosets.append(coset)
        remaining -= coset
    index = {x: i for i, coset in enumerate(cosets) for x in coset}
    return [tuple(index[min(coset) ^ (1 << j)] for coset in cosets) for j in range(p)]


def center_fixed_dimension(generators, total, epsilon):
    relation = ((1 << total) - 1) | (epsilon << total)
    pivot = relation.bit_length() - 1
    quotient_basis = [1 << i for i in range(total + 1) if i != pivot]
    columns = []
    for vector in quotient_basis:
        column = 0
        for j, permutation in enumerate(generators):
            difference = reindex(vector & ((1 << total) - 1), permutation)
            difference ^= vector & ((1 << total) - 1)
            if difference >> pivot & 1:
                difference ^= relation
            column |= difference << ((total + 1) * j)
        columns.append(column)
    return total - rank(columns)


def permutation_checks(producer_profiles):
    spaces = {(p, d): rref_subspaces(p, d) for p in range(5) for d in range(p + 1)}
    actions = {(p, H): orbit_action(H, p) for (p, _), family in spaces.items() for H in family}
    counts = Counter()
    direct_checks = 0
    bounds = {}
    for a in (4, 6):
        for b in range(1, 9 - a):
            total = a + b
            epsilon = (a // 2 + b) & 1
            for A in partitions(a):
                for B in partitions(b):
                    if any(size > 2 for size in B):
                        continue
                    orbit_sizes = A + B
                    logs = [size.bit_length() - 1 for size in orbit_sizes if size > 1]
                    for p in range(max(logs, default=0), sum(logs) + 1):
                        for stabilizers in product(*(spaces[p, p - s] for s in logs)):
                            intersection = set(range(1 << p))
                            for H in stabilizers:
                                intersection.intersection_update(H)
                            if intersection != {0}:
                                continue
                            generators = [[] for _ in range(p)]
                            offset = 0
                            nonfixed = iter(stabilizers)
                            for size in orbit_sizes:
                                if size == 1:
                                    for generator in generators:
                                        generator.append(offset)
                                else:
                                    H = next(nonfixed)
                                    for j, action in enumerate(actions[p, H]):
                                        generators[j].extend(offset + target for target in action)
                                offset += size
                            assert offset == total
                            invariant = center_fixed_dimension(generators, total, epsilon)
                            fixed = orbit_sizes.count(1)
                            extra = (0 if fixed or epsilon else
                                     p - rank(x for H in stabilizers for x in H))
                            assert invariant == len(orbit_sizes) + extra
                            direct_checks += 1
                            key = (a, b, A, B, p, extra)
                            counts[key] += 1
                            fA, fB = A.count(1), B.count(1)
                            qA, qB = len(A) - fA, len(B) - fB
                            fixed_and_orbit = 9 * fA // 2 + 7 * qA + 5 * fB + 8 * qB + extra + p
                            nonzero = fixed_and_orbit + 2 + qA
                            zero = fixed_and_orbit + (2 + 2 * qA if fA >= 4 else
                                                     2 * qA if fA == 2 else 2 * qA - 1)
                            assert nonzero <= 5 * total and zero <= 5 * total
                            bounds[key] = (invariant, nonzero, zero)
    seen = set()
    for row in producer_profiles:
        key = (row['a'], row['b'], tuple(row['A_orbit_sizes']), tuple(row['B_orbit_sizes']),
               row['permutation_rank'], row['extra_invariant_center_dimension'])
        assert key not in seen
        seen.add(key)
        assert counts[key] == row['faithful_dual_systems']
        assert bounds[key] == (row['invariant_center_dimension'],
                               row['bound_nu_nonzero_on_kernel'], row['bound_nu_zero_on_kernel'])
    assert seen == set(counts)
    return dict(profiles=len(counts), faithful_stabilizer_systems=sum(counts.values()),
                direct_quotient_center_checks=direct_checks,
                maximum_excess=max(max(bounds[key][1:]) - 5 * (key[0] + key[1]) for key in counts))


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    artifact = ROOT / 'results/round6_e8_mixed_higha.json'
    data = json.loads(artifact.read_text())
    for name, digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    original = json.loads((ROOT / 'results/neighbours_round5.json').read_text())
    expected = {(r['c'], r['A_type_one'], r['B_type_zero'], r['identity_factors'])
                for r in original['E8_all_involution_classes']
                if r['swaps'] == 0 and r['A_type_one'] in (4, 6) and r['B_type_zero'] > 0}
    actual = set()
    for row in data['records']:
        text = row['class_id']
        values = {part.split('=')[0]: int(part.split('=')[1])
                  for part in text.removeprefix('E8(').removesuffix(')').replace(';', ',').split(',')}
        c, a, b, u = row['c'], values['a'], values['b'], values['i']
        assert values['p'] == 0 and c == 8 * values['t'] == 8 * (a + b + u)
        actual.add((c, a, b, u))
        assert row['base_rank'] == row['full_rank_exact'] == 5 * c // 8
        assert row['gain_bound'] == 0
    assert actual == expected and len(actual) == len(data['records']) == 13
    assert {(r['a'], r['b']) for r in data['glue']} == {(a, b) for a in (4, 6) for b in range(1, 9 - a)}
    for row in data['capacities']:
        f, n, b = row['fixed_E7'], row['N_models'], row['fixed_D8']
        restored_code_capacity = (5 * (8 * n + 16 * b)) // 16
        center_quotient_code = restored_code_capacity - n - b
        capacity = center_quotient_code + 2 * n + 3 * (f - n)
        assert capacity == row['center_quotient_capacity'] <= 7 * f // 2 + 4 * b
    output = dict(status='PASS', environment=os.environ['CONDA_PREFIX'], new_exact_classes=13,
                  rational_glue=glue_checks(data['glue']), strong_OR=strong_or_checks(),
                  permutations=permutation_checks(data['permutation_profiles']),
                  capacities_checked=len(data['capacities']),
                  artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
                  dependency_sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                      for name in (*data['source_sha256'], 'scripts/verify_round6_e8_mixed_higha.py')},
                  scope='Independent finite checks and structural review; cited theorem inputs remain explicit')
    (ROOT / 'results/round6_e8_mixed_higha_verification.json').write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
