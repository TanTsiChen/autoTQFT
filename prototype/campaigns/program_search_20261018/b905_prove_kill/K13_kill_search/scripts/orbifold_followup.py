"""Exact low-weight characters and a rank-increasing, non-KILL neighbour.

The group-theoretic proof is in K13_REPORT.tex, not in these character
calculations. Historical nonlattice48.json is deliberately left unchanged.
Quarter-weight indices are used throughout the character calculation.
"""
from collections import Counter
from fractions import Fraction
from pathlib import Path
from math import isqrt
import json
import os
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def multiply(a, b, limit=12):
    out = Counter()
    for i, x in a.items():
        for j, y in b.items():
            if i+j <= limit:
                out[i+j] += x*y
    return dict(sorted(out.items()))


def e8_lattice_series(shift, limit=12, trace_vector=None):
    """Enumerate every momentum within the exact norm bound, in 2E8.

    An E8 momentum is x/2, all x coordinates have the same parity and
    sum(x)=0 mod 4. shift is twice the momentum shift. Weight is norm/8.
    """
    theta = Counter()
    budget = 2*limit
    for parity in (0, 1):
        def walk(i, remaining, total, character, norm):
            if i == 8:
                if total % 4 == 0:
                    assert norm % 2 == 0
                    sign = 1 if trace_vector is None or character//2 % 2 == 0 else -1
                    if trace_vector is not None:
                        assert character % 2 == 0
                    theta[norm//2] += sign
                return
            bound = isqrt(remaining)
            for y in range(-bound, bound+1):
                x = y-shift[i]
                if x % 2 == parity:
                    walk(i+1, remaining-y*y, total+x,
                         character+(trace_vector[i]*x if trace_vector is not None else 0),
                         norm+y*y)
        walk(0, budget, 0, 0, 0)
    # Eight integral-moded oscillators.
    oscillator = {0: 1}
    for n in range(1, limit//4+1):
        factor = {4*n*k: int(sp.binomial(k+7, 7)) for k in range(limit//(4*n)+1)}
        oscillator = multiply(oscillator, factor, limit)
    return multiply(theta, oscillator, limit)


def character_data():
    zero = (0,)*8
    alpha = (1, -1)+(0,)*6
    twice_unit = (2,)+(0,)*7
    e8 = e8_lattice_series(zero)
    e8_trace = {'I': e8,
                'A': e8_lattice_series(zero, trace_vector=alpha),
                'B': e8_lattice_series(zero, trace_vector=twice_unit)}
    e8_twist = {'I': e8,
                'A': e8_lattice_series(alpha),
                'B': e8_lattice_series(twice_unit)}
    assert [e8[i] for i in (0, 4, 8, 12)] == [1, 248, 4124, 34752]
    assert (e8_trace['A'][4], e8_trace['B'][4]) == (24, -8)
    # A swap has weight n/2+1/2 on seed weight n (BDM).
    swap_twist = {2+i//2: x for i, x in e8.items() if 2+i//2 <= 8}
    swap_trace = {2*i: x for i, x in e8.items() if 2*i <= 8}
    labels = ['III', 'IIB', 'IBB', 'BBB', 'AAI', 'AAB', 'SI', 'SB']
    types = {
        'III': 'E8^3', 'IIB': 'D8 E8^2', 'IBB': 'D8^2 E8',
        'BBB': 'D8^3', 'AAI': 'E7^2 A1^2 E8', 'AAB': 'E7^2 A1^2 D8',
        'SI': 'E8(level 2) E8', 'SB': 'E8(level 2) D8',
    }
    # These are whole twisted modules, not just their integral halves.
    moon = {'I': {0: 1, 8: 196884},
            '2A': {2: 1, 6: 4372, 8: 96256},
            '2B': {4: 24, 6: 4096, 8: 98304}}
    moon_trace2 = {'I': 196884, '2A': 4372, '2B': 276}
    rows, kdata = [], {}
    for label in labels:
        if label.startswith('S'):
            trace = multiply(swap_trace, e8_trace[label[1]], 8)
            twist = multiply(swap_twist, e8_twist[label[1]], 8)
        else:
            trace, twist = {0: 1}, {0: 1}
            for a in label:
                trace = multiply(trace, e8_trace[a], 8)
                twist = multiply(twist, e8_twist[a], 8)
        kdata[label] = {'trace': trace, 'twisted': twist,
                        'fixed_weight_one_type': types[label]}
        for h in moon:
            if h == 'I' and label == 'III':
                continue
            twisted = multiply(moon[h], twist, 8)
            fixed1 = (744+trace.get(4, 0))//2
            fixed2 = (393768+moon_trace2[h]+trace.get(8, 0))//2
            addition1, addition2 = twisted.get(4, 0), twisted.get(8, 0)
            resolved = h == 'I' or (h == '2A' and label == 'III')
            reason = ('Product with a charge-24 neighbour; use the supplied charge-24 '
                      'bound and the type-zero Monster involutions.' if h == 'I' else
                      'The 2A orbifold of moonshine is moonshine.' if resolved else
                      'Low-weight character data do not bound all elementary actions.')
            rows.append({'moonshine_class': h, 'e8_class': label,
                         'fixed_weight_one_type': types[label],
                         'untwisted_weight_one': fixed1,
                         'twisted_weight_one': addition1,
                         'orbifold_weight_one': fixed1+addition1,
                         'untwisted_weight_two': fixed2,
                         'twisted_weight_two': addition2,
                         'orbifold_weight_two': fixed2+addition2,
                         'status': 'excluded' if resolved else 'unresolved',
                         'r_upper': 30 if resolved else None, 'reason': reason})
    assert len(rows) == 23
    return {'unit': 'index i denotes q^(i/4)', 'e8': e8, 'e8_trace': e8_trace,
            'e8_twisted': e8_twist, 'moonshine_twisted': moon,
            'e8_cubed_classes': kdata, 'classes': rows,
            'excluded_classes': sum(r['status'] == 'excluded' for r in rows),
            'unresolved_classes': sum(r['status'] == 'unresolved' for r in rows)}


def matrix_strings(matrix):
    return [[str(x) for x in row] for row in matrix.tolist()]


def neighbour():
    # A24 lives in the sum-zero hyperplane of Q^25.
    roots = sp.Matrix(23, 25, lambda i, j: int(j == i)-int(j == i+1))
    v = sp.Matrix([[sp.Rational(24, 5)]+[-sp.Rational(1, 5)]*24])
    original = roots.col_join(v)
    fixed = original.copy()
    fixed[0, :] *= 2
    other = fixed.copy()
    other[23, :] /= 2
    grams = [a*a.T for a in (original, fixed, other)]
    assert [g.det() for g in grams] == [1, 4, 1]
    assert all(x.q == 1 for g in grams for x in g)
    assert all(g[i, i] % 2 == 0 for g in grams for i in range(24))
    assert (v*v.T)[0] == 24
    assert list(original*v.T) == [5]+[0]*22+[24]
    # Orthogonal D24 coordinates f_i=(1/5, e_i-(1/20)*1_24).
    frame = sp.Matrix(24, 25, lambda i, j:
                      sp.Rational(1, 5) if j == 0 else
                      int(j == i+1)-sp.Rational(1, 20))
    assert frame*frame.T == sp.eye(24)
    assert sum((frame[i, :] for i in range(24)), sp.zeros(1, 25)) == v
    inverse_coordinates = (other*frame.T).inv()
    d_roots = sp.Matrix(24, 24, lambda i, j:
                        int(j == i)-int(j == i+1) if i < 23 else
                        int(j in (22, 23)))
    d_plus = d_roots.col_join(sp.ones(1, 24)/2)
    embedding = d_plus*inverse_coordinates
    assert all(x.q == 1 for x in embedding)
    # D24^+ has determinant 1; this inclusion proves equality.
    return {'central_charge': 24, 'original': 'A24 Niemeier', 'orbifold': 'D24^+',
            'v': [str(x) for x in v], 'v_norm': 24,
            'original_basis': matrix_strings(original),
            'fixed_basis': matrix_strings(fixed), 'neighbour_basis': matrix_strings(other),
            'orthonormal_frame': matrix_strings(frame),
            'd24_plus_generators_in_neighbour': matrix_strings(embedding),
            'gram_determinants': [1, 4, 1],
            'original_anomaly_free_rank': 13, 'neighbour_anomaly_free_rank': 15,
            'diagonal_product': {'factor_1': 'V_A24', 'factor_2': 'V_moonshine',
                                 'involution': 't_v tensor identity',
                                 'sum_of_factor_ranks': 28,
                                 'orbifold_rank': 30, 'c': 48,
                                 'both_factor_involutions_nonidentity': False},
            'scope': 'Disproves the statement allowing one trivial factor action; '
                     'does not settle the version requiring both actions nontrivial.'}


def d24_witness():
    # One generator (the last block's constant word) is omitted modulo volume.
    block = [(1 << 16)-1]+[sum(((j >> i) & 1) << j for j in range(16)) for i in range(4)]
    full_basis = [x << (16*b) for b in range(3) for x in block]
    basis = full_basis[:10]+full_basis[11:]
    words = [0]
    for x in basis:
        words += [w ^ x for w in words]
    assert len(set(words)) == 2**14 and (1 << 48)-1 not in words
    assert all(w.bit_count() % 8 == 0 for w in words)
    assert all((a & b).bit_count() % 4 == 0 for a in basis for b in basis)
    ground = Counter()
    for w in words:
        k = w.bit_count()
        for central in (0, 1):
            rho = (Fraction(central, 2) if k == 0 else Fraction(min(k, 48-k), 16))
            assert (rho*2).denominator == 1
            ground[str(rho)] += 1
    return {'c': 24, 'rank': 15, 'code_basis': full_basis,
            'complement_basis': basis, 'central_generator': '-1 in HSpin(48)',
            'elements': 2**15, 'method': 'Clifford squares, intersections and fermionic weights',
            'ground_weight_counts': dict(ground)}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    chars = character_data()
    data = {
        'status': 'PARTIAL: swap family excluded; mixed family remains unresolved',
        'unresolved_route_families': 1,
        'supersedes': 'The two route-family statuses in historical nonlattice48.json',
        'swap': {'status': 'excluded', 'c': 48, 'weight_one': 0, 'weight_two': 196884,
                 'fixed_point_module_lowest_weights': ['0', '2', '3', '3/2'],
                 'fixed_point_automorphism_group': 'Monster',
                 'quantum_centralizer': '2 x Monster',
                 'griess_action_image': 'Monster',
                 'griess_kernel_elementary_two_rank': 1,
                 'maximal_anomaly_free_rank': 16, 'ordinary_elementary_two_rank': 16,
                 'full_automorphism_group_identified': False,
                 'proof': 'Module-weight distinction, simple-current lifting, and the '
                          'algebraic self-centralizing-involution kernel lemma in the report.',
                 'remaining_group_question': 'Possible automorphisms invisible on weight two; '
                                            'they cannot increase elementary 2-rank.'},
        'mixed': chars,
        'rank_increasing_neighbour': neighbour(),
        'd24_rank15_witness': d24_witness(),
        'dependencies': ['BDM twisted-sector theorem; regular cyclic orbifold theory',
                         'Shimakura simple-current lifting (1310.6832, Proposition 1.4)',
                         'Dong-Griess algebraicity (math/0106051, Theorem 2.4)',
                         'Aut(Griess)=Monster; supplied certified Monster rank 15',
                         'Supplied charge-24 bounds for Niemeier VOAs and B8,1 E8,2',
                         'The elementary rank and lattice anomaly results used in K1/K9']}
    path = ROOT/'results/orbifold_followup.json'
    path.write_text(json.dumps(data, indent=2)+'\n')
    print('Swap: exact anomaly-free rank 16. Mixed:', chars['excluded_classes'],
          'excluded and', chars['unresolved_classes'], 'unresolved involution classes.')
    print('A24 -> D24^+ neighbour: rank 13 -> 15; with moonshine, 28 -> 30 (not a KILL).')


if __name__ == '__main__':
    main()
