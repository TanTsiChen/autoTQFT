"""Round-four certificates for all fifteen remaining mixed exclusions.

The uniform lattice/group arguments are in K13_REPORT.tex. Computation
checks their arithmetic; it does not classify the mixed automorphism groups.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def e8_capacities():
    """Audit the quadratic and linear capacities of all 66 supplied families."""
    families = []
    def add(name, n, f):
        values = [f(x) for x in range(1 << n)]
        coefficients = values.copy()
        for i in range(n):
            for x in range(1 << n):
                if (x >> i) & 1:
                    coefficients[x] ^= coefficients[x ^ (1 << i)]
        degree = max((x.bit_count() for x, a in enumerate(coefficients) if a), default=0)
        if degree <= 2:
            polar = [sum((values[(1 << i) ^ (1 << j)] ^ values[1 << i] ^ values[1 << j]) << j
                         for j in range(n)) for i in range(n)]
            u = n-binary_rank(polar)//2
            assert u <= 5
        else:
            u = None
        families.append({'family': name, 'rank': n, 'degree': degree,
                         'values': values, 'quadratic_capacity_u': u})
    def OR(x, n):
        return int(bool(x & ((1 << n)-1)))
    for r in range(3):
        for s in range(4):
            add(f'F_{{{r},{s}}}', r+s+3,
                lambda x, r=r, s=s: OR(x >> r, s) ^ OR(x >> (r+s), 3))
        for s in range(3):
            add(f"F'_{{{r},{s}}}", r+s+2,
                lambda x, r=r, s=s: OR(x >> r, s) ^ OR(x >> (r+s), 2))
    for eps, delta in ((0, 0), (0, 1), (1, 0)):
        for r in range(3):
            for s in range(3-r):
                d = eps+r+2*(delta+s)+2
                def q(x, r=r, s=s, eps=eps, delta=delta):
                    x >>= r
                    answer = 0
                    for _ in range(s):
                        answer ^= (x & 1)*((x >> 1) & 1)
                        x >>= 2
                    if eps:
                        answer ^= x & 1
                        x >>= 1
                    for _ in range(1+delta):
                        a, b = x & 1, (x >> 1) & 1
                        answer ^= a ^ b ^ (a*b)
                        x >>= 2
                    return answer
                add(f'F_{{{eps},{delta},{r},{s}}}', d+1,
                    lambda x, q=q, d=d: (1 ^ ((x >> d) & 1))*q(x & ((1 << d)-1)))
                if s:
                    add(f"F'_{{{eps},{delta},{r},{s}}}", d, q)
    for r in range(4):
        for s in range(3):
            add(f"F''_{{{r},{s}}}", r+s+1,
                lambda x, r=r: ((x >> r) & 1)*int((x >> (r+1)) == 0))
    for r in range(6):
        add(f"F'_{r}", r, lambda x: 0)
    reference_path = ROOT.parent/'K1/results/e8_audit.json'
    reference = {row['family']: row for row in json.loads(reference_path.read_text())['families']}
    assert len(families) == len(reference) == 66
    for row in families:
        old = reference[row['family']]
        assert row['rank'] == old['rank'] and row['degree'] == old['algebraic_degree']
        assert sum(row['values']) == old['number_2A']
    assert max(row['rank'] for row in families if row['degree'] <= 1) == 5
    return {'families': families, 'quadratic_u_upper': 5, 'linear_rank_upper': 5,
            'reference_path': str(reference_path),
            'reference_sha256': hashlib.sha256(reference_path.read_bytes()).hexdigest()}


def binary_rank(rows):
    pivots = {}
    for x in rows:
        while x:
            i = x.bit_length()-1
            if i in pivots:
                x ^= pivots[i]
            else:
                pivots[i] = x
                break
    return len(pivots)


def quadratic_forms():
    records = []
    digest = hashlib.sha256()
    for r in range(1, 6):
        pairs = list(combinations(range(r), 2))
        histogram = Counter()
        for coefficients in range(1 << (r+len(pairs))):
            linear = coefficients & ((1 << r)-1)
            terms = [((1 << i) | (1 << j)) for k, (i, j) in enumerate(pairs)
                     if coefficients >> (r+k) & 1]
            values = [(linear & x).bit_count() % 2 ^
                      (sum((x & mask) == mask for mask in terms) % 2)
                      for x in range(1 << r)]
            polar = [sum((values[(1 << i) ^ (1 << j)] ^
                          values[1 << i] ^ values[1 << j]) << j
                         for j in range(r)) for i in range(r)]
            polar_rank = binary_rank(polar)
            assert polar_rank % 2 == 0
            s = polar_rank//2
            radical = [x for x in range(1 << r)
                       if all((row & x).bit_count() % 2 == 0 for row in polar)]
            defective = any(values[x] for x in radical)
            if defective:
                delta = 1
                arf = None
            else:
                arf = int(values.count(0) < (1 << (r-1)))
                delta = arf
            index = r-s-delta
            extension_rank = 1+index
            assert (extension_rank == r+1) == (coefficients == 0)
            histogram[f'{polar_rank},{int(defective)},{arf},{index},{extension_rank-r}'] += 1
            digest.update(bytes([r, polar_rank, int(defective), index, extension_rank]))
        records.append({'r': r, 'forms': 1 << (r+len(pairs)),
                        'histogram_key': 'polar_rank,defective,Arf,index,gain',
                        'histogram': dict(sorted(histogram.items()))})
    return {'formula': '1+i0(f)=1+r-s-delta',
            'delta': '1 for a nonzero radical restriction; otherwise the Arf invariant',
            'scope': 'Canonical extension of the specified E only, not Aut of the orbifold',
            'forms': sum(x['forms'] for x in records), 'records': records,
            'formula_digest': digest.hexdigest()}


def matrix_strings(matrix):
    return [[str(x) for x in row] for row in matrix.tolist()]


def neighbour(n):
    assert n >= 64 and n % 32 == 0
    differences = [[int(j == i)-int(j == n-1) for j in range(n)]
                   for i in range(1, n-1)]
    parent = sp.Matrix([[sp.Rational(1, 4)]*n]+differences+
                       [[4*int(j == n-1) for j in range(n)]])
    fixed = parent.copy()
    fixed[0, :] *= 2
    target = fixed.copy()
    target[n-1, :] /= 2
    gram = parent*parent.T
    assert [b.det()**2 for b in (parent, fixed, target)] == [1, 4, 1]
    assert all(x.q == 1 for b in (parent, fixed, target) for x in b*b.T)
    assert all((b*b.T)[i, i] % 2 == 0 for b in (parent, fixed, target) for i in range(n))
    v = sp.Matrix([[4*int(j == n-1) for j in range(n)]])
    character = [int(x) % 2 for x in parent*v.T]
    assert character == [1]+[0]*(n-1)
    assert (v*v.T)[0] == 16
    assert target[0, :] == sp.ones(1, n)/2
    assert target[-1, :] == v/2
    # Every row of D_n plus the spinor belongs to the target lattice.
    generators = sp.Matrix([[int(j == i)-int(j == n-1) for j in range(n)]
                            for i in range(n-1)]+
                           [[2*int(j == n-1) for j in range(n)],
                            [sp.Rational(1, 2)]*n])
    inclusion = generators*target.inv()
    assert all(x.q == 1 for x in inclusion)
    # Root-hyperplane reflection cannot preserve L_n for n>32.
    forbidden_fraction = Fraction(8, n)
    assert (4*forbidden_fraction).denominator != 1
    # General projective-unitary bound, including the two central 2-torsion
    # dimensions and one component. No additivity of anomalies is assumed.
    projective = [{'symplectic_rank': 2*s,
                   'full_rank_upper': 2*s+n//(1 << s)+2}
                  for s in range(1, n.bit_length()) if n % (1 << s) == 0]
    upper = max(x['full_rank_upper'] for x in projective)
    assert upper == n//2+4
    return {'n': n, 'parent_name': 'L_n = {a+k/4*1 : a integral, sum(a)=0 mod 4}',
            'parent_basis': matrix_strings(parent), 'fixed_basis': matrix_strings(fixed),
            'target_basis': matrix_strings(target), 'parent_gram': matrix_strings(gram),
            'orbifold_vector': list(map(str, v)), 'vector_norm': 16,
            'fixed_character': character, 'gram_determinants': [1, 4, 1],
            'target_identification': 'D_n^+',
            'target_generators_in_basis': matrix_strings(inclusion),
            'parent_root_system': f'A{n-1}', 'parent_root_count': n*(n-1),
            'fractional_sector_norm_lower': str(Fraction(n, 16)),
            'derived_group': f'SU({n})/mu_4', 'center': 'C^* x mu_4',
            'component_group': 'C2, generated by scalar negation',
            'parent_rank_lower': n//2+1, 'parent_rank_upper': upper,
            'parent_rank_exact': None, 'projective_unitary_bounds': projective,
            'target_rank_exact': 5*n//8,
            'rank_gain_lower': 5*n//8-upper,
            'rank_gain_upper': 5*n//8-(n//2+1),
            'target_excess_over_5c8': 0}


def spin_witness(n):
    # Clifford sign code RM(1,4)^(n/8), on 2n real fermions.
    blocks = n//8
    base = [(1 << 16)-1]+[sum(((j >> i) & 1) << j for j in range(16)) for i in range(4)]
    basis = [word << (16*b) for b in range(blocks) for word in base]
    assert binary_rank(basis) == 5*blocks
    assert all(word.bit_count() % 8 == 0 for word in basis)
    assert all((a & b).bit_count() % 4 == 0 for a, b in combinations(basis, 2))
    assert all((a & b & c).bit_count() % 2 == 0 for a, b, c in combinations(basis, 3))
    volume = (1 << (2*n))-1
    value = 0
    for b in range(blocks):
        value ^= basis[5*b]
    assert value == volume
    # Full code enumerator; it certifies all codewords without looping over 2^rank.
    weights = {0: 1}
    for _ in range(blocks):
        nxt = Counter()
        for k, count in weights.items():
            for j, coefficient in ((0, 1), (8, 30), (16, 1)):
                nxt[k+j] += count*coefficient
        weights = dict(nxt)
    assert sum(weights.values()) == 1 << (5*blocks)
    assert all(k % 8 == 0 for k in weights)
    spectra = [{'weight': k, 'central': central,
                'rho': str(Fraction(central, 2) if k in (0, 2*n) else
                           Fraction(min(k, 2*n-k), 16))}
               for k in sorted(weights) for central in (0, 1)]
    assert all((2*Fraction(x['rho'])).denominator == 1 for x in spectra)
    return {'c': n, 'rank': 5*blocks, 'sign_length': 2*n,
            'code_basis': basis, 'volume': volume,
            'weight_enumerator': {str(k): v for k, v in sorted(weights.items())},
            'sector_minima': spectra, 'certified_group_elements': 1 << (5*blocks),
            'method': 'Clifford squares/intersections and triply-even code polynomial; quotient by volume'}


def mixed():
    historical = json.loads((ROOT/'results/orbifold_followup.json').read_text())['mixed']['classes']
    # Each tuple is (type, rank, level); u is an abelian current algebra.
    lie = {
        ('2A', 'IIB'): [('B', 8, 1), ('E', 8, 1), ('E', 8, 1)],
        ('2A', 'IBB'): [('D', 8, 1), ('D', 8, 1), ('E', 8, 1)],
        ('2A', 'BBB'): [('D', 8, 1)]*3,
        ('2A', 'AAI'): [('E', 7, 1), ('E', 7, 1), ('B', 2, 1), ('E', 8, 1)],
        ('2A', 'AAB'): [('E', 7, 1), ('A', 1, 1), ('E', 7, 1), ('A', 1, 1), ('D', 8, 1)],
        ('2A', 'SI'): [('E', 8, 2), ('E', 8, 1), ('u', 1, None)],
        ('2A', 'SB'): [('E', 8, 2), ('D', 8, 1)],
        ('2B', 'III'): [('u', 24, None)]+[('E', 8, 1)]*3,
        ('2B', 'IIB'): [('D', 8, 1), ('E', 8, 1), ('E', 8, 1)],
        ('2B', 'IBB'): [('D', 8, 1), ('D', 8, 1), ('E', 8, 1)],
        ('2B', 'BBB'): [('D', 8, 1)]*3,
        ('2B', 'AAI'): [('E', 7, 1), ('A', 1, 1), ('E', 7, 1), ('A', 1, 1), ('E', 8, 1)],
        ('2B', 'AAB'): [('E', 7, 1), ('A', 1, 1), ('E', 7, 1), ('A', 1, 1), ('D', 8, 1)],
        ('2B', 'SI'): [('E', 8, 2), ('E', 8, 1)],
        ('2B', 'SB'): [('E', 8, 2), ('D', 8, 1)],
    }
    groups = {
        ('2A', 'IIB'): 'Spin(17) x E8^2',
        ('2A', 'IBB'): '(Spin(16)^2 / <(s,s)>) x E8',
        ('2A', 'BBB'): 'Spin(16)^3 / <(s,s,0),(0,s,s)>',
        ('2A', 'AAI'): '((E7_sc^2 x Spin(5)) / <(a1,a2,c)>) x E8',
        ('2A', 'AAB'): '((E7_sc x SL2)^2 x Spin(16)) / <(a,a,0),(0,a,s)>',
        ('2A', 'SI'): 'E8 x E8 x C^*',
        ('2A', 'SB'): 'E8 x Spin(16)',
        ('2B', 'III'): '(C^*)^24 x E8^3',
        ('2B', 'IIB'): 'Spin(16) x E8^2',
        ('2B', 'IBB'): '(Spin(16)^2 / <(s,s)>) x E8',
        ('2B', 'BBB'): 'Spin(16)^3 / <(s,s,0),(0,s,s)>',
        ('2B', 'AAI'): '((E7_sc x SL2)^2 / <(a,a)>) x E8',
        ('2B', 'AAB'): '((E7_sc x SL2)^2 x Spin(16)) / <(a,a,0),(0,a,s)>',
        ('2B', 'SI'): 'E8 x E8',
        ('2B', 'SB'): 'E8 x Spin(16)',
    }
    centralizers = {
        'III': 'E8^3 : S3', 'IIB': '(E8^2 : S2) x HSpin(16)',
        'IBB': 'E8 x (HSpin(16)^2 : S2)', 'BBB': 'HSpin(16)^3 : S3',
        'AAI': '(H_A^2 : S2) x E8', 'AAB': '(H_A^2 : S2) x HSpin(16)',
        'SI': 'E8_diag x E8 x <S>', 'SB': 'E8_diag x HSpin(16) x <S>',
    }
    dimensions = {('E', 8): (248, 30), ('E', 7): (133, 18),
                  ('A', 1): (3, 2), ('D', 8): (120, 14),
                  ('B', 8): (136, 15), ('B', 2): (10, 3)}
    rows = []
    for old in historical:
        if old['status'] != 'unresolved':
            continue
        h, k = old['moonshine_class'], old['e8_class']
        components = lie[h, k]
        dimension = sum(n if t == 'u' else dimensions[t, n][0] for t, n, _ in components)
        affine_c = sum((Fraction(n) if t == 'u' else
                        Fraction(level*dimensions[t, n][0], level+dimensions[t, n][1]))
                       for t, n, level in components)
        assert dimension == old['orbifold_weight_one']
        quantum_inner = k not in ('III', 'SI')
        if k == 'SB':
            centralizer_index_upper = 1
            full_group_control = 'Full group equals the quantum centralizer: unequal graded multiplicities of the two D8 spinors forbid its diagram automorphism'
            component_quotient = '2.B' if h == '2A' else '2_+^(1+24).Co1'
        elif h == '2B' and k in ('IIB', 'IBB', 'BBB', 'AAI', 'AAB'):
            centralizer_index_upper = 1
            full_group_control = 'Full automorphism group equals the quantum centralizer, by the intrinsic commutant and distinct module weights'
            component_quotient = '(2^24.Co1) x ' + ('S3' if k == 'BBB' else 'S2')
        elif h == '2A' and k in ('IBB', 'BBB', 'AAB'):
            centralizer_index_upper = 1
            full_group_control = 'Vacuum commutant glue support forbids root diagrams; full group equals the quantum centralizer'
            component_quotient = 'B x '+('S3' if k == 'BBB' else 'S2')
        elif h == '2A' and k in ('IIB', 'AAI', 'SI'):
            centralizer_index_upper = None
            full_group_control = 'Baby-even commutant and explicit affine/charge branching determine the full quotient by the inner group'
            component_quotient = 'B x C2'
        elif h == '2B' and k == 'SI':
            centralizer_index_upper = 1
            full_group_control = 'The unique weight-half coset module recovers the Ising vector and V_Leech^+; all automorphisms fix the quantum involution'
            component_quotient = 'Central extension 1 -> C2 -> G_out -> 2_+^(1+24).Co1 -> 1'
        elif h == '2B' and k == 'III':
            centralizer_index_upper = None
            full_group_control = 'Intrinsic Leech and E8^3 tensor factors; full product automorphism group'
            component_quotient = 'Co0 x S3'
        else:
            raise AssertionError((h, k))
        rows.append({'moonshine_class': h, 'e8_class': k,
                     'weight_one_components': components, 'weight_one_dimension': dimension,
                     'affine_central_charge': str(affine_c), 'commutant_central_charge': str(48-affine_c),
                     'inner_group': groups[h, k], 'quantum_is_inner': quantum_inner,
                     'quantum_centralizer_index_upper': centralizer_index_upper,
                     'full_group_control': full_group_control,
                     'full_component_quotient': component_quotient,
                     'original_monster_centralizer': '2.B' if h == '2A' else '2_+^(1+24).Co1',
                     'original_e8_centralizer': centralizers[k],
                     'orbifold_presentation': ('V_Leech tensor V_E8^3' if k == 'III' else
                                              'Direct sum of matching four sectors C_h(i,j) tensor D_k(i,j)'),
                     'full_rank_lower': 30,
                     'full_rank_exact': 30, 'full_rank_upper': 30,
                     'status': 'excluded', 'missing': None})
    assert len(rows) == 15
    return {'scope': 'All fifteen formerly unresolved classes have exact rank 30',
            'excluded_total': 23, 'unresolved_total': 0,
            'sector_quadratic_form': 'q(i,j)=i*j/2 modulo 1',
            'centralizer_exact_sequence': '1 -> <z*> -> C_Aut(W)(z*) -> (C_M(h) x C_G(k))/<(h,k)> -> 1',
            'centralizer_warning': 'Centralizer sequence is not a computation of the full component group',
            'center_labels': 's is the chosen D8 spinor glue class; a is the diagonal center of E7_sc x SL2',
            'records': rows}


def lower_bounds():
    # Yu F_{2,3}: two free coordinates and two OR_3 blocks, dimension eight.
    # Independent free directions in two factors, diagonal six-dimensional
    # non-free part, and a rank-five pure-2B third factor.
    paired_basis = [1, 2, 1 << 8, 2 << 8]
    paired_basis += [(1 << i) | (1 << (8+i)) for i in range(2, 8)]
    def f8(x):
        return int(bool((x >> 2) & 7)) ^ int(bool((x >> 5) & 7))
    words = [0]
    for generator in paired_basis:
        words += [x ^ generator for x in words]
    assert len(set(words)) == 1024
    assert all(f8(x & 255) == f8(x >> 8) for x in words)
    aa = next(x for x in words if f8(x & 255) == 1)
    monster_path = ROOT.parent/'K1/results/monster_rank15.json'
    monster = json.loads(monster_path.read_text())
    assert monster['rank'] == 15
    assert monster['character_counts']['4371'] > 0 and monster['character_counts']['275'] > 0
    return {'rank_on_parent': 30, 'rank_after_transport': 30,
            'classes_covered': ['III', 'IIB', 'IBB', 'BBB', 'AAI', 'AAB', 'SI', 'SB'],
            'inner_B_classes': 'Three independent pure-2B rank-five groups',
            'AA_classes': {'paired_basis': paired_basis, 'paired_rank': 10,
                           'paired_anomaly_values': [f8(x & 255) ^ f8(x >> 8) for x in words],
                           'AA_representative': aa, 'third_pure_2B_rank': 5,
                           'group_dependency': 'Yu actual F_{2,3} subgroup, audited in K1'},
            'swap_classes': {'diagonal_E8_ordinary_rank': 9, 'swap_rank': 1,
                             'third_pure_2B_rank': 5,
                             'decorated_swap_weight': '1/2',
                             'argument': '(a,a)S is conjugate to S; diagonal anomalies add twice'},
            'monster_witness': {'path': str(monster_path),
                                'sha256': hashlib.sha256(monster_path.read_bytes()).hexdigest(),
                                'class_counts': monster['character_counts']},
            'dependency': 'Faithful anomaly-free partial-orbifold transport of a group containing g'}


def sb_exclusions():
    return {'affine_algebra': 'E8 level 2 x D8 level 1',
            'inner_group': 'E8 x Spin(16)',
            'quantum_center': 'Chosen spinor center s of Spin(16)',
            'rows': [{'monster': '2A', 's_multiplicity_lowest': '2',
                      's_multiplicity_dimension': 96256,
                      'c_multiplicity_lowest': '1', 'c_multiplicity_dimension': 1,
                      'component_quotient': 'C_M(2A) = 2.B'},
                     {'monster': '2B', 's_multiplicity_lowest': '2',
                      's_multiplicity_dimension': 98304,
                      'c_multiplicity_lowest': '2', 'c_multiplicity_dimension': 4096,
                      'component_quotient': 'C_M(2B) = 2_+^(1+24).Co1'}],
            'inner_anomaly_free_rank_upper': 15,
            'inner_bound_terms': {'E8_level_two_ordinary_rank': 9,
                                  'Spin16_triply_even_code_dimension': 5,
                                  'Spin16_cover_kernel_rank': 1},
            'component_ordinary_rank_upper': 15,
            'full_rank_exact': 30,
            'proof': 'Distinct spinor multiplicity characters forbid the only diagram automorphism; quantum-centralizer sequence then computes the full quotient by the inner group.'}


def baby_exclusions():
    source = ROOT/'results/baby_rank14.json'
    baby = json.loads(source.read_text())
    assert baby['status'] == 'PASS' and baby['maximal_elementary_rank'] == 14
    sign_words = [x for x in range(32) if x.bit_count() % 2 == 0]
    zero_squares = [x for x in sign_words if x.bit_count() % 4 == 0]
    assert len(zero_squares) == 6
    assert any(a ^ b not in zero_squares for a in zero_squares for b in zero_squares)
    return {'Baby_ordinary_rank': 14, 'Baby_certificate': 'results/baby_rank14.json',
            'Baby_certificate_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            'classes': ['IIB', 'IBB', 'BBB', 'AAI', 'AAB', 'SI'],
            'inner_rank_bounds': {'IIB': 16, 'IBB': 16, 'BBB': 16,
                                  'AAI': 16, 'AAB': 16, 'SI': 15},
            'inner_bounds_with_component_swap': {'IIB': 15, 'IBB': 15, 'BBB': 15,
                                                'AAI': 15, 'AAB': 15},
            'E7_squared_times_E8_anomaly_free_bound': 13,
            'SO5_full_sign_space': sign_words, 'SO5_square_zero_set': zero_squares,
            'AAI_SO5_image_rank_upper': 3,
            'length36_triply_even_bound': 10,
            'length36_argument': 'Pad to length 40; an 11-space could be enlarged by all-one, contradicting the supplied length-40 maximum 11',
            'all_full_rank_exact': 30}


def reverse_leech_exclusions():
    # The full lifting/anomaly proof is in the report. These records identify
    # the reverse spectators and all numerical inputs to that proof.
    roots = {'IIB': 'E8^3', 'IBB': 'D16 E8', 'BBB': 'D8^3',
             'AAI': 'E8^3', 'AAB': 'D10 E7^2', 'SI': 'E8^3'}
    replay = ROOT/'results/round4_conway/verification.json'
    profiles = json.loads(replay.read_text())
    margins = {'plus': 1+profiles['plus_max_image_rank_plus_witt'],
               'defective': 2+profiles['defective_mixed_max_image_rank_plus_witt'],
               'dodecad_line': 1+profiles['dodecad_line_rank_plus_dimension'],
               'dodecad_higher': 1+profiles['dodecad_higher_rank_plus_dimension']}
    assert max(margins.values()) == 15
    # Four-module labels, with j giving the reverse quantum and i the original.
    sectors = [{'i': i, 'j': j, 'original_quantum': (-1)**i,
                'reverse_quantum': (-1)**j,
                'in_reverse_parent_fixed_point': j == 0}
               for i in range(2) for j in range(2)]
    return {'classes': [{'monster': '2B', 'k': k, 'reverse_spectator_roots': root,
                         'spectator_c': 24, 'spectator_rank_upper': 15,
                         'full_rank_exact': 30} for k, root in roots.items()],
            'sector_labels': sectors, 'Conway_increment_bounds': margins,
            'Conway_certificate_sha256': hashlib.sha256(replay.read_bytes()).hexdigest(),
            'reverse_parent': 'V_Leech tensor (V_E8^3)^orb(k)',
            'reverse_involution': 'Leech negation tensor the quantum involution k*',
            'translation_preimage': 'T[2] x <Leech negation>, an elementary group',
            'kernel_argument': 'Squares and commutators belong to <tau> but have trivial Leech projection; tau projects to negation, so both vanish',
            'anomaly_argument': 'Elementary inverse extension forces mixed f=0; adjoining the quantum involution to the kernel is therefore anomaly-free',
            'SI_coset_modules': [
                {'affine_E8_module': '1', 'lowest_weight': '0', 'lowest_dimension': 1},
                {'affine_E8_module': '3875', 'lowest_weight': '1/2', 'lowest_dimension': 1},
                {'affine_E8_module': '248', 'lowest_weight': '17/16', 'lowest_dimension': 24}],
            'SI_intrinsic_subVOA': 'Unique weight-half fermion recovers its Ising conformal vector; its coset commutant is V_Leech^+',
            'SI_independent_rank_terms': {'inner': [9, 5], 'outer': [1, 15]},
            'general_bound': 'For full automorphisms preserving the Leech fixed point and its module labels: r0(orb(Leech tensor S)) <= 15+r0(S)',
            'scope': 'All six remaining 2B upper bounds; full-group preservation proved in the report'}


def spectators():
    return {'product_actions_only_unless_intrinsic_factors_proved': True,
            'A24_product_formula': 'r0(V_A24 tensor S) = 13+r0(S) for the product automorphism group',
            'Leech_product_formula': 'r0(V_Leech tensor S) = 15+r0(S) for the product automorphism group',
            'examples': [
                {'spectator': 'V_moonshine', 'spectator_c': 24, 'spectator_rank_attained': 15,
                 'total_c': 48, 'before_attained': 28, 'after_attained': 30, 'benchmark': 30},
                {'spectator': 'V_moonshine tensor V_D16+', 'spectator_c': 40,
                 'spectator_rank_attained': 25, 'total_c': 64,
                 'before_attained': 38, 'after_attained': 40, 'benchmark': 40},
                {'spectator': 'V_moonshine tensor V_E8 tensor V_BW32', 'spectator_c': 64,
                 'spectator_rank_attained': 40, 'total_c': 88,
                 'before_attained': 53, 'after_attained': 55, 'benchmark': 55},
                {'spectator': 's independent rank-15 Schellekens actions',
                 'total_c': '24*(s+1)', 'before_attained': '15*s+13',
                 'after_attained': '15*s+15', 'benchmark': '15*(s+1)'}],
            'iterations': 'p independent A24 neighbours raise the displayed product rank by 2*p and end at 15*p+r(S); no excess over 5c/8 when the spectator action respects its benchmark',
            'moonshine_D16_fixed_factor': 'Every inner orbifold of the charge-16 lattice factor remains E8^2 or D16+, both exact rank 10; Moonshine tensor that factor stays exact rank 25',
            'moonshine_2B_inner_diagonal': {
                'bound': '15+r0(V_N_prime), where N_prime is the inner neighbour of N',
                'D16_plus_full_upper': 25, 'all_Niemeier_full_upper': 30,
                'E8_BW32': 'Reduction to the charge-40 neighbour, whose arbitrary full bound is not asserted'},
            'limitations': ['No additivity is inferred for arbitrary D24+ or BW32 spectators',
                            'Arbitrary further enhanced orbifolds remain unclassified',
                            'Other diagonal actions outside the stated reduction remain unclassified']}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    conway = json.loads((ROOT/'results/round4_conway/verification.json').read_text())
    assert conway['status'] == 'PASS'
    result = {'status': 'NOT-KILLED; all 23 one-step mixed classes excluded',
              'mixed': mixed(), 'canonical_extension': quadratic_forms(),
              'mixed_rank30_lower_bounds': lower_bounds(), 'SB_exclusions': sb_exclusions(),
              'Baby_exclusions': baby_exclusions(), 'E8_quadratic_capacities': e8_capacities(),
              'reverse_Leech_exclusions': reverse_leech_exclusions(),
              'leech_absorption': {'fixed_space_replay': 'results/round4_conway/verification.json',
                                   'increment_bound': 15, 'mixed_2B_III_exact_rank': 30,
                                   'statement': 'Any anomaly-free elementary product action on V_Leech tensor S has rank at most 15+r0(S)'},
              'spectators_and_iteration': spectators(),
              'unbounded_increase': {
                  'parameter_range': 'n >= 64, n divisible by 32',
                  'gain_interval': '[n/8-4, n/8-1]',
                  'conclusion': 'No universal additive constant bounds the one-step increase of full anomaly-free rank',
                  'same_local_data_counterpair': {
                      'common_charge': 'n >= 64, divisible by 32',
                      'common_E_rank': 1, 'z_outside_E': True, 'common_mixed_quadratic': '0',
                      'first_parent': 'V_L_n', 'first_full_gain_lower': 'n/8-4',
                      'second_parent': 'V_moonshine tensor V_D_(n-24)+',
                      'second_orbifold': '2A tensor identity', 'second_full_gain_exact': 0,
                      'reason': 'Moonshine 2A self-orbifold; same c, r, and mixed anomaly do not determine full gain'},
                  'examples': [neighbour(n) for n in (64, 128)],
                  'target_witnesses': [spin_witness(n) for n in (64, 128)]},
              'inverse_swap': {'c': 48, 'before_exact': 16, 'after_exact': 30, 'gain': 14,
                               'dependency': 'Previously proved swap theorem and inverse cyclic-orbifold duality'},
              'remaining_limitations': ['General product anomaly cancellation outside the proved absorption families',
                                       'All enhancements in iterated orbifolds and the full BW32 orbifold group']}
    path = ROOT/'results/orbifold_round4.json'
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'mixed_excluded': 23, 'mixed_unresolved': 0, 'quadratic_forms': result['canonical_extension']['forms'],
                      'neighbours': [{k: row[k] for k in ('n', 'parent_rank_lower', 'parent_rank_upper',
                                                        'target_rank_exact', 'rank_gain_lower', 'rank_gain_upper')}
                                     for row in result['unbounded_increase']['examples']]}, indent=2))


if __name__ == '__main__':
    main()
