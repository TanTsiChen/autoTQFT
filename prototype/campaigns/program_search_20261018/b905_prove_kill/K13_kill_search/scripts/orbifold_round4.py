"""Round-four certificates, with unresolved full-group bounds kept explicit.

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
        ('2A', 'AAI'): '(E7_sc^2 x Spin(5) x E8) / finite central kernel (not determined here)',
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
        if h == '2B' and k in ('IIB', 'IBB', 'BBB', 'AAI', 'AAB'):
            centralizer_index_upper = 1
            full_group_control = 'Full automorphism group equals the quantum centralizer, by the intrinsic commutant and distinct module weights'
        elif h == '2A' and k in ('IBB', 'BBB', 'AAB'):
            centralizer_index_upper = 2
            full_group_control = 'Quantum centralizer has index at most two, by the four-module fusion quadratic form'
        else:
            centralizer_index_upper = None
            full_group_control = 'Full component/enhancement control remains incomplete'
        rows.append({'moonshine_class': h, 'e8_class': k,
                     'weight_one_components': components, 'weight_one_dimension': dimension,
                     'affine_central_charge': str(affine_c), 'commutant_central_charge': str(48-affine_c),
                     'inner_group': groups[h, k], 'quantum_is_inner': quantum_inner,
                     'quantum_centralizer_index_upper': centralizer_index_upper,
                     'full_group_control': full_group_control,
                     'original_monster_centralizer': '2.B' if h == '2A' else '2_+^(1+24).Co1',
                     'original_e8_centralizer': centralizers[k],
                     'orbifold_presentation': ('V_Leech tensor V_E8^3' if k == 'III' else
                                              'Direct sum of matching four sectors C_h(i,j) tensor D_k(i,j)'),
                     'full_rank_exact': None, 'full_rank_upper': None,
                     'status': 'unresolved',
                     'missing': 'All elementary subgroups and their anomalies in the full automorphism group'})
    assert len(rows) == 15
    return {'scope': 'All fifteen formerly unresolved one-step classes; no rank exclusion inferred from the table',
            'excluded_total': 8, 'unresolved_total': 15,
            'sector_quadratic_form': 'q(i,j)=i*j/2 modulo 1',
            'centralizer_exact_sequence': '1 -> <z*> -> C_Aut(W)(z*) -> (C_M(h) x C_G(k))/<(h,k)> -> 1',
            'centralizer_warning': 'Centralizer sequence is not a computation of the full component group',
            'center_labels': 's is the chosen D8 spinor glue class; a is the diagonal center of E7_sc x SL2',
            'records': rows}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    result = {'status': 'NOT-KILLED; mixed full-group rank problem remains unresolved',
              'mixed': mixed(), 'canonical_extension': quadratic_forms(),
              'unbounded_increase': {
                  'parameter_range': 'n >= 64, n divisible by 32',
                  'gain_interval': '[n/8-4, n/8-1]',
                  'conclusion': 'No universal additive constant bounds the one-step increase of full anomaly-free rank',
                  'examples': [neighbour(n) for n in (64, 128)],
                  'target_witnesses': [spin_witness(n) for n in (64, 128)]},
              'inverse_swap': {'c': 48, 'before_exact': 16, 'after_exact': 30, 'gain': 14,
                               'dependency': 'Previously proved swap theorem and inverse cyclic-orbifold duality'},
              'remaining_limitations': ['Fifteen mixed full automorphism/anomaly bounds',
                                       'General product anomaly cancellation',
                                       'All enhancements in iterated orbifolds and the full BW32 orbifold group']}
    path = ROOT/'results/orbifold_round4.json'
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'mixed_unresolved': 15, 'quadratic_forms': result['canonical_extension']['forms'],
                      'neighbours': [{k: row[k] for k in ('n', 'parent_rank_lower', 'parent_rank_upper',
                                                        'target_rank_exact', 'rank_gain_lower', 'rank_gain_upper')}
                                     for row in result['unbounded_increase']['examples']]}, indent=2))


if __name__ == '__main__':
    main()
