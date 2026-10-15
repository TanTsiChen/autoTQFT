"""Exact checks accompanying NONPOINTED_ROUTE.tex. Run in <local-python-env>.

This verifies finite arithmetic, fusion rules, and small-group module-category
data. It does not verify the categorical coend construction or any pentagon.
"""

from collections import Counter
from itertools import permutations
import json
from pathlib import Path

import sympy as sp


class Group:
    def __init__(self, name, elements, mul, unit):
        self.name, self.elements, self.mul, self.unit = name, tuple(elements), mul, unit
        self.inv = {
            a: next(b for b in self.elements if mul(a, b) == unit and mul(b, a) == unit)
            for a in self.elements
        }
        assert all(mul(mul(a, b), c) == mul(a, mul(b, c))
                   for a in self.elements for b in self.elements for c in self.elements)

    def closure(self, generators):
        subgroup = set(generators) | {self.unit}
        while True:
            enlarged = subgroup | {self.mul(a, b) for a in subgroup for b in subgroup}
            if enlarged == subgroup:
                return frozenset(subgroup)
            subgroup = enlarged

    def subgroups(self):
        known = {frozenset([self.unit])}
        pending = list(known)
        while pending:
            subgroup = pending.pop()
            for g in self.elements:
                if g not in subgroup:
                    larger = self.closure(set(subgroup) | {g})
                    if larger not in known:
                        known.add(larger)
                        pending.append(larger)
        return sorted(known, key=lambda s: (len(s), repr(sorted(s))))

    def conjugate(self, a, g):
        return self.mul(self.mul(g, a), self.inv[g])

    def conjugacy_classes(self):
        remaining, classes = set(self.elements), []
        while remaining:
            a = min(remaining)
            cls = {self.conjugate(a, g) for g in self.elements}
            classes.append(cls)
            remaining -= cls
        return classes

    def degrees(self):
        """Determine degrees from class number, abelianization, and sum of squares.

        These constraints have a unique solution for the groups in this script.
        No uniqueness assertion is made for general groups.
        """
        commutators = [self.mul(self.mul(self.mul(a, b), self.inv[a]), self.inv[b])
                       for a in self.elements for b in self.elements]
        derived = self.closure(commutators)
        linear = len(self.elements) // len(derived)
        rank = len(self.conjugacy_classes())
        candidates = []

        def solve(count, mass, lower, entries):
            if count == 0:
                if mass == 0:
                    candidates.append([1] * linear + entries)
                return
            for degree in range(lower, sp.integer_nthroot(mass, 2)[0] + 1):
                if count * degree * degree <= mass:
                    solve(count - 1, mass - degree * degree, degree, entries + [degree])

        solve(rank - linear, len(self.elements) - linear, 2, [])
        assert len(candidates) == 1, (self.name, candidates)
        return candidates[0]


def dihedral(n):
    return Group(f'Dihedral_order_{2*n}', [(i, j) for i in range(n) for j in range(2)],
                 lambda a, b: ((a[0] + (-1)**a[1] * b[0]) % n, (a[1] + b[1]) % 2),
                 (0, 0))


def dicyclic(n):
    return Group(f'Dicyclic_order_{4*n}', [(i, j) for i in range(2*n) for j in range(2)],
                 lambda a, b: ((a[0] + (-1)**a[1] * b[0]
                                + n * ((a[1] + b[1]) // 2)) % (2*n),
                               (a[1] + b[1]) % 2), (0, 0))


def alternating_four():
    def even(p):
        return sum(p[i] > p[j] for i in range(4) for j in range(i+1, 4)) % 2 == 0
    elements = [p for p in permutations(range(4)) if even(p)]
    return Group('A4', elements, lambda a, b: tuple(a[b[i]] for i in range(4)),
                 tuple(range(4)))


def fiber_dual_data(group):
    """All fiber functors for these groups, via central-type (L, alpha).

    The module-category classification is a mathematical input, not a result
    of this script. The only nontrivial square subgroup orders here are 4.
    A cyclic subgroup of order 4 has no nondegenerate cocycle. V4 has exactly
    one nontrivial cocycle class, which is nondegenerate. For intersections
    of order <= 2 the ratio cocycle is trivial. For intersection V4,
    conjugation fixes its unique nontrivial class, so the ratio is trivial.
    """
    records = []
    for subgroup in group.subgroups():
        is_v4 = len(subgroup) == 4 and all(group.mul(a, a) == group.unit for a in subgroup)
        if len(subgroup) != 1 and not is_v4:
            continue
        remaining, degrees, cosets = set(group.elements), [], []
        while remaining:
            g = min(remaining)
            double_coset = {group.mul(group.mul(a, g), b) for a in subgroup for b in subgroup}
            conjugated = {group.conjugate(a, g) for a in subgroup}
            intersection = subgroup & conjugated
            size = len(intersection)
            assert size in (1, 2, 4)
            assert all(group.mul(a, b) == group.mul(b, a)
                       for a in intersection for b in intersection)
            degrees.extend([len(subgroup) // size] * size)
            cosets.append({'double_coset_size': len(double_coset), 'intersection_order': size})
            remaining -= double_coset
        degrees.sort()
        assert sum(d*d for d in degrees) == len(group.elements)
        records.append({
            'subgroup_order': len(subgroup),
            'subgroup': [list(g) for g in sorted(subgroup)],
            'cocycle': 'trivial' if len(subgroup) == 1 else 'unique_nondegenerate_V4_class',
            'double_cosets': cosets,
            'dual_degrees': degrees,
            'passes_degree_matching': degrees == group.degrees(),
        })
    return {'order': len(group.elements), 'degrees': group.degrees(), 'fiber_functors': records}


def s3_checks():
    # Column j of these matrices is the product with simple j.
    unit = sp.eye(3)
    sign = sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, 1]])
    standard = sp.Matrix([[0, 0, 1], [0, 0, 1], [1, 1, 1]])
    dims = sp.Matrix([1, 1, 2])
    assert sign**2 == unit and sign * standard == standard
    assert standard**2 == unit + sign + standard
    induction_k = sum((m*m for m in [unit, sign, standard]), sp.zeros(3))
    gram = induction_k + dims*dims.T
    center_branching = sp.Matrix([
        [1, 0, 0], [0, 1, 0], [0, 0, 1],  # identity class
        [1, 0, 1], [0, 1, 1],             # transposition class
        [1, 1, 0], [0, 0, 1], [0, 0, 1], # three-cycle class
    ])
    assert center_branching.T * center_branching == induction_k
    assert gram * dims == 12*dims
    assert (dims.T * gram * dims)[0] == 72

    group = dihedral(3)
    indicators = {}
    for n in range(1, 13):
        roots = 0
        for g in group.elements:
            power = group.unit
            for _ in range(n):
                power = group.mul(power, g)
            roots += power == group.unit
        assert roots == 1 + 3*(n % 2 == 0) + 2*(n % 3 == 0)
        indicators[str(n)] = roots

    cases = {}
    for k in [3, 4]:
        kappa = 6*k
        d = (kappa + sp.sqrt(kappa*kappa + 24)) / 2
        assert sp.simplify(d*d - kappa*d - 6) == 0
        defect = sp.simplify(kappa*kappa + kappa - ((6+d*d) - 4 + 2))
        assert defect > 0
        # Character coefficient comparison is a+dt = 1+kd for each of 6 idempotents.
        # Each standard-channel multiplicity m satisfies 2m <= 1, so all are zero.
        allowed_standard_multiplicities = [m for m in range(3) if 2*m <= 1]
        assert allowed_standard_multiplicities == [0]
        assert 6*max(allowed_standard_multiplicities) < 2
        a, b = 0, 1
        hom_counts = {}
        for n in range(1, 7):
            hom_counts[str(n)] = a
            a, b = b, 6*a + kappa*b
        cases[str(k)] = {
            'kappa': kappa, 'positive_dimension': str(d),
            'spherical_dimension_polynomial': [1, -kappa, -6],
            'recoupling_X_output_size': 6+kappa*kappa,
            'recoupling_K_output_sizes': [kappa, kappa, 2*kappa],
            'U_transpose_b': [kappa, kappa, 2*kappa],
            'b_square_sum': 12+kappa*kappa,
            'hom_unit_X_power': hom_counts,
            'budget_defect': str(defect),
            'budget_defect_decimal': str(sp.N(defect, 18)),
            'trace_obstruction': 'All six m_standard,g = 0, contradicting their sum = 2.',
        }
    return {
        'simple_degrees': list(dims), 'K_induction_gram': induction_k.tolist(),
        'C_induction_gram_on_K': gram.tolist(),
        'ZK_branching': center_branching.tolist(),
        'ZK_dimensions': list(center_branching*dims),
        'ZK_twist_exponents_mod_6': [0, 0, 0, 0, 3, 0, 2, 4],
        'regular_indicators_t_n': indicators, 'cases': cases,
    }


def main():
    groups = {
        'S3': dihedral(3), 'D4_order_8': dihedral(4), 'Q8': dicyclic(2),
        'A4': alternating_four(), 'D6_order_12': dihedral(6), 'Dic3_order_12': dicyclic(3),
    }
    group_data = {name: fiber_dual_data(group) for name, group in groups.items()}
    for name, record in group_data.items():
        passes = [f for f in record['fiber_functors'] if f['passes_degree_matching']]
        assert bool(passes) == (name == 'D6_order_12')
    # Character-level control from the rational Frobenius example in the status:
    # K = Rep(Q8), d = 8, kappa = 7. The K channel lies at the identity of Q8;
    # the seven X channels lie at its nonidentity elements. Irrational
    # coefficient separation must NOT be used on this example.
    rational_a = [8] + [0] * 7
    rational_t = [0] + [1] * 7
    assert 8**2 == 8 + 7*8
    assert [a + 8*t for a, t in zip(rational_a, rational_t)] == [8] * 8
    output = {
        'scope': 'Exact finite checks; categorical trace and module-category classification are inputs.',
        'small_group_fiber_duals': group_data, 'Rep_S3': s3_checks(),
        'rational_Q8_character_control': {
            'N': 8, 'kappa': 7, 'd': 8,
            'integral_character_coefficients': rational_a,
            'T_character_coefficients': rational_t,
            'trace_coefficients': [8] * 8,
            'scope': 'Character-level consistency only; irrationality is essential for degree matching.',
        },
    }
    destination = Path(__file__).resolve().parent / 'nonpointed_results.json'
    destination.write_text(json.dumps(output, indent=2, default=lambda x: int(x)) + '\n')
    print(f'Exact checks passed. Wrote {destination.name}.')
    for name, record in group_data.items():
        spectra = Counter(tuple(f['dual_degrees']) for f in record['fiber_functors'])
        print(f'{name}: degrees={record["degrees"]}; dual spectra={dict(spectra)}')
    for k, record in output['Rep_S3']['cases'].items():
        print(f'S3 k={k}: d={record["positive_dimension"]}, '
              f'Gram b^2={record["b_square_sum"]}, excluded by the trace coefficient test.')


if __name__ == '__main__':
    main()
