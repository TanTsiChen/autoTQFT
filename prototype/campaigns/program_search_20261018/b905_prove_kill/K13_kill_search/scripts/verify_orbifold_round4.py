"""Independent round-four arithmetic, without imports from the producer.

The full VOA/group arguments are in the report; this audits their finite data.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import os
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def subspaces(n):
    spaces = {frozenset([0])}
    layer = spaces
    while layer:
        nxt = set()
        for space in layer:
            for x in range(1, 1 << n):
                if x not in space:
                    larger = space | frozenset(x ^ y for y in space)
                    if larger not in spaces:
                        nxt.add(larger)
        spaces |= nxt
        layer = nxt
    return sorted([(len(s).bit_length()-1, sum(1 << x for x in s)) for s in spaces], reverse=True)


def verify_quadratics(expected):
    digest = hashlib.sha256()
    forms = 0
    associativity = 0
    for record in expected['records']:
        n = record['r']
        spaces = subspaces(n)
        pairs = list(combinations(range(n), 2))
        histogram = Counter()
        for coefficients in range(1 << (n+len(pairs))):
            linear = [(coefficients >> i) & 1 for i in range(n)]
            cross = [((coefficients >> (n+i)) & 1) for i in range(len(pairs))]
            def omega(x, y):
                answer = sum(linear[i]*((x >> i) & 1)*((y >> i) & 1) for i in range(n))
                answer += sum(cross[k]*((x >> j) & 1)*((y >> i) & 1)
                              for k, (i, j) in enumerate(pairs))
                return answer % 2
            f = [omega(x, x) for x in range(1 << n)]
            zeros = sum((1 << x) for x, value in enumerate(f) if value == 0)
            index = next(d for d, space in spaces if (space & zeros) == space)
            # Obtain polar rank from the number of distinct row combinations.
            rows = [sum((f[(1 << i) ^ (1 << j)] ^ f[1 << i] ^ f[1 << j]) << j
                        for j in range(n)) for i in range(n)]
            row_space = {0}
            for row in rows:
                row_space |= {x ^ row for x in row_space}
            polar_rank = len(row_space).bit_length()-1
            radical = [x for x in range(1 << n)
                       if all((x & row).bit_count() % 2 == 0 for row in rows)]
            defective = any(f[x] for x in radical)
            arf = None if defective else int(sum(f) > (1 << (n-1)))
            histogram[f'{polar_rank},{int(defective)},{arf},{index},{1+index-n}'] += 1
            digest.update(bytes([n, polar_rank, int(defective), index, 1+index]))
            # Bilinear omega gives the actual central-extension multiplication.
            # Check the associator independently for every x,y,z at n<=3.
            if n <= 3:
                table = [[omega(x, y) for y in range(1 << n)] for x in range(1 << n)]
                for x, y, z in product(range(1 << n), repeat=3):
                    assert table[x][y] ^ table[x ^ y][z] ^ table[y][z] ^ table[x][y ^ z] == 0
                    associativity += 1
                for x, y in product(range(1 << n), repeat=2):
                    assert table[x][y] ^ table[y][x] == f[x ^ y] ^ f[x] ^ f[y]
            forms += 1
        assert dict(histogram) == record['histogram']
    assert forms == expected['forms'] == 33866
    assert digest.hexdigest() == expected['formula_digest']
    return {'quadratic_forms_compared_with_all_subspaces': forms,
            'extension_associativity_triples': associativity,
            'formula_digest': digest.hexdigest()}


def load_matrix(rows):
    return sp.Matrix([[sp.Rational(x) for x in row] for row in rows])


def member_parent(vector):
    residue = vector[0] % 1
    if 4*residue not in (0, 1, 2, 3):
        return False
    integral = [x-residue for x in vector]
    return all(x.q == 1 for x in integral) and sum(integral) % 4 == 0


def member_target(vector):
    # Standard D_n^+ coordinate description.
    residue = vector[0] % 1
    return residue in (0, sp.Rational(1, 2)) and all((x-residue).q == 1 for x in vector) and sum(x-residue for x in vector) % 2 == 0


def verify_neighbour(record):
    n = record['n']
    bases = [load_matrix(record[key]) for key in ('parent_basis', 'fixed_basis', 'target_basis')]
    parent, fixed, target = bases
    for i, basis in enumerate(bases):
        gram = basis*basis.T
        assert gram.det() == (1, 4, 1)[i]
        assert all(x.q == 1 for x in gram)
        assert all(gram[j, j] % 2 == 0 for j in range(n))
    assert all(member_parent(list(parent[i, :])) for i in range(n))
    assert all(member_target(list(target[i, :])) for i in range(n))
    for trans in (fixed*parent.inv(), fixed*target.inv()):
        assert all(x.q == 1 for x in trans) and abs(trans.det()) == 2
    vector = sp.Matrix([[sp.Rational(x) for x in record['orbifold_vector']]])
    assert vector.dot(vector) == 16
    assert [int(x) % 2 for x in parent*vector.T] == record['fixed_character']
    assert all(int(x) % 2 == 0 for x in fixed*vector.T)
    assert all(x.q == 1 for x in vector/2*target.inv())
    assert any(x.q != 1 for x in vector/2*fixed.inv())
    # Exhaust every norm-two integer vector. Fractional vectors have norm >=n/16>2.
    root_count = 0
    target_roots = 0
    for i, j in combinations(range(n), 2):
        for a, b in product((-1, 1), repeat=2):
            root = [sp.Integer(0)]*n
            root[i], root[j] = sp.Integer(a), sp.Integer(b)
            present = member_parent(root)
            assert present == (a == -b)
            root_count += present
            assert member_target(root)
            target_roots += 1
    assert root_count == record['parent_root_count'] == n*(n-1)
    assert target_roots == 2*n*(n-1)
    # The only other component candidates differ from -I by line reflection.
    reflected = [-sp.Rational(8, n)]*n
    reflected[-1] += 4
    assert not member_parent(reflected)
    assert Fraction(record['fractional_sector_norm_lower']) > 2
    candidates = [2*s+n//(2**s)+2 for s in range(1, n.bit_length()) if n % (2**s) == 0]
    assert record['parent_rank_upper'] == max(candidates) == n//2+4
    assert record['rank_gain_lower'] == n//8-4
    assert record['rank_gain_upper'] == n//8-1
    return {'c': n, 'integer_norm_two_vectors_checked': target_roots,
            'parent_rank_interval': [n//2+1, n//2+4], 'target_rank': 5*n//8,
            'gain_interval': [n//8-4, n//8-1]}


def shifted_minimum(n, k, central):
    # Twice the shift h is integral. Work with twice the momentum, so the
    # exact squared norm is sum(y_i^2)/4. Track parity of the D_n integer part.
    best = None
    shifts = [1]*(k//2)+[0]*(n-k//2)
    shifts[0] += 2*central
    for sector in (0, 1):
        dp = {0: 0}
        for shift in shifts:
            nxt = {}
            for residue, cost in dp.items():
                for parity in (0, 1):
                    # t=parity mod 2. The full progression has spacing four
                    # in y=2t+sector+shift; find its exact nearest point to 0.
                    offset = 2*parity+sector+shift
                    quotient = (-offset)//4
                    square = min((offset+4*quotient)**2, (offset+4*(quotient+1))**2)
                    next_residue = residue ^ parity
                    nxt[next_residue] = min(nxt.get(next_residue, 10**30), cost+square)
            dp = nxt
        best = dp[0] if best is None else min(best, dp[0])
    return Fraction(best, 8)


def verify_spin(record):
    n = record['c']
    # Enumerate the 32 local words independently, then convolve their weights.
    block_basis = record['code_basis'][:5]
    local = [0]
    for generator in block_basis:
        local += [word ^ generator for word in local]
    assert len(set(local)) == 32
    local_weights = Counter(word.bit_count() for word in local)
    assert local_weights == {0: 1, 8: 30, 16: 1}
    weight_polynomial = Counter({0: 1})
    for block in range(n//8):
        assert record['code_basis'][5*block:5*block+5] == [w << (16*block) for w in block_basis]
        nxt = Counter()
        for a, coefficient in weight_polynomial.items():
            for b, multiplicity in local_weights.items():
                nxt[a+b] += coefficient*multiplicity
        weight_polynomial = nxt
    assert {str(k): v for k, v in weight_polynomial.items()} == record['weight_enumerator']
    for case in record['sector_minima']:
        actual = shifted_minimum(n, case['weight'], case['central'])
        assert actual == Fraction(case['rho']), (n, case, actual)
        assert (2*actual).denominator == 1
    assert sum(weight_polynomial.values()) == record['certified_group_elements'] == 2**record['rank']
    assert record['rank'] == 5*n//8
    return {'c': n, 'rank': record['rank'], 'group_elements_certified': record['certified_group_elements'],
            'exact_shifted_norm_sectors_checked': len(record['sector_minima'])}


def verify_mixed(data):
    old = json.loads((ROOT/'results/orbifold_followup.json').read_text())['mixed']['classes']
    old = {(r['moonshine_class'], r['e8_class']): r for r in old if r['status'] == 'unresolved'}
    rows = data['records']
    assert set(old) == {(r['moonshine_class'], r['e8_class']) for r in rows}
    for row in rows:
        dimension = 0
        central_charge = Fraction(0)
        for typ, rank, level in row['weight_one_components']:
            if typ == 'u':
                dimension += rank
                central_charge += rank
                continue
            if typ == 'A':
                dim, dual_coxeter = rank*(rank+2), rank+1
            elif typ == 'B':
                dim, dual_coxeter = rank*(2*rank+1), 2*rank-1
            elif typ == 'D':
                dim, dual_coxeter = rank*(2*rank-1), 2*rank-2
            else:
                dim, dual_coxeter = {7: (133, 18), 8: (248, 30)}[rank]
            dimension += dim
            central_charge += Fraction(level*dim, level+dual_coxeter)
        assert dimension == old[row['moonshine_class'], row['e8_class']]['orbifold_weight_one']
        assert central_charge == Fraction(row['affine_central_charge'])
        assert central_charge+Fraction(row['commutant_central_charge']) == 48
        assert row['full_rank_lower'] == 30
        assert row['status'] == 'excluded' and row['full_rank_exact'] == row['full_rank_upper'] == 30
        assert row['missing'] is None
        if row['moonshine_class'] == '2B' and row['e8_class'] != 'III':
            assert row['quantum_centralizer_index_upper'] == 1
    assert sum(row['status'] == 'excluded' for row in rows) == 15
    assert data['excluded_total'] == 23 and data['unresolved_total'] == 0
    # Center characters of the enhanced E7^2 Spin5 affine module support.
    support = (0, 3, 5, 6)
    annihilator = [z for z in range(8) if all((z & x).bit_count() % 2 == 0 for x in support)]
    assert annihilator == [0, 7]
    return {'lie_dimension_and_level_accounts': len(rows),
            'new_full_group_rank_exclusions': 15, 'remaining_upper_bound_problems': 0,
            'enhanced_E7_E7_Spin5_central_kernel': annihilator,
            'scope': 'Lie/group proofs and all fifteen exclusions are in the report; this verifies their numerical data'}


def verify_new_exclusions(data):
    old = json.loads((ROOT/'results/orbifold_followup.json').read_text())['mixed']
    sb = data['SB_exclusions']
    for row in sb['rows']:
        h = row['monster']
        trace = {'2A': 4372, '2B': 276}[h]
        assert row['s_multiplicity_dimension'] == (196884-trace)//2
        assert Fraction(row['s_multiplicity_lowest']) == 2
        half = [(Fraction(int(k), 4), value) for k, value in old['moonshine_twisted'][h].items()
                if int(k) % 4 == 2]
        weight, dimension = min(half)
        assert Fraction(row['c_multiplicity_lowest']) == weight+Fraction(1, 2)
        assert row['c_multiplicity_dimension'] == dimension
        assert (row['s_multiplicity_lowest'], row['s_multiplicity_dimension']) != (row['c_multiplicity_lowest'], dimension)
    assert sum(sb['inner_bound_terms'].values()) == 15
    assert sb['inner_anomaly_free_rank_upper']+sb['component_ordinary_rank_upper'] == 30
    replay = json.loads((ROOT/'results/round4_conway/verification.json').read_text())
    assert replay['status'] == 'PASS' and replay['mixed_parameters'] == 2040404
    for source in replay['source_manifest']:
        raw = Path(source['path']).read_bytes()
        assert len(raw) == source['bytes'] and hashlib.sha256(raw).hexdigest() == source['sha256']
    for name in ('mixed_profiles.csv', 'pure_octad_profiles.csv'):
        left = (ROOT/'results/round4_conway/symplectic/results'/name).read_text()
        right = (ROOT/'results/round4_conway/direct_values/results'/name).read_text()
        assert left == right
    assert 1+replay['plus_max_image_rank_plus_witt'] == 15
    assert 2+replay['defective_mixed_max_image_rank_plus_witt'] <= 15
    assert 1+replay['dodecad_line_rank_plus_dimension'] <= 15
    return {'SB_spinor_pairs_distinguished': 2,
            'Leech_complete_mixed_image_profiles_replayed_twice': 2040404,
            'exact_rank_30_classes': ['2A,SB', '2B,SB', '2B,III']}


def verify_lower_bounds(data):
    paired = data['AA_classes']
    basis = paired['paired_basis']
    group = {0}
    for g in basis:
        group |= {x ^ g for x in group}
    assert len(group) == 2**10
    def indicator(v):
        # Independent algebraic-normal-form evaluation of OR_3 + OR_3.
        value = 0
        for shift in (2, 5):
            a, b, c = [(v >> (shift+i)) & 1 for i in range(3)]
            value ^= a ^ b ^ c ^ (a*b) ^ (a*c) ^ (b*c) ^ (a*b*c)
        return value
    assert all(indicator(x & 255) == indicator(x >> 8) for x in group)
    aa = paired['AA_representative']
    assert aa in group and indicator(aa & 255) == indicator(aa >> 8) == 1
    assert not any(paired['paired_anomaly_values'])
    assert 10+paired['third_pure_2B_rank'] == 15
    assert sum(data['swap_classes'][k] for k in ('diagonal_E8_ordinary_rank', 'swap_rank', 'third_pure_2B_rank')) == 15
    source = data['monster_witness']
    raw = Path(source['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source['sha256']
    monster = json.loads(raw)
    assert monster['all_products_distinct'] == 32768 and monster['all_products_square_to_one']
    assert sum(monster['character_counts'].values()) == 32768
    assert monster['character_counts']['275'] > 0 and monster['character_counts']['4371'] > 0
    for k in ('IIB', 'IBB', 'BBB', 'AAI', 'AAB', 'SI', 'SB'):
        assert k in data['classes_covered']
    return {'paired_E8_elements_checked': len(group), 'rank_30_transport_classes': 15,
            'scope': 'Uses K1 actual Monster and E8 subgroup certificates and regular orbifold transport'}


def verify_baby(data):
    path = ROOT/data['Baby_certificate']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == data['Baby_certificate_sha256']
    baby = json.loads(path.read_text())
    assert baby['status'] == 'PASS' and baby['maximal_elementary_rank'] == 14
    for name, digest in baby['source_sha256'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest
    scans = [json.loads((ROOT/f'results/round4_baby/{name}.json').read_text())
             for name in ('symplectic', 'direct_values')]
    assert scans[0] == scans[1]
    scan = scans[0]
    assert sum(scan['histogram'].values()) == scan['compatible_point_parameters'] == 2403912
    assert sum(scan['pure_histogram'].values()) == scan['pure_compatible_points'] == 303080
    assert max(map(int, scan['histogram'])) == max(map(int, scan['pure_histogram'])) == 14
    assert baby['Co1_sylow_order_log2']-(len(baby['sylow_orbit']).bit_length()-1) == baby['point_stabilizer_order_log2'] == 18
    assert 23+18 == baby['normal_extraspecial_order_log2']+baby['point_stabilizer_order_log2'] == baby['Baby_order_log2_2part']
    shell = {int(k): v for k, v in baby['Leech_shell_pairing_counts'].items()}
    assert sum(shell.values()) == 196560 and all(shell[-k] == v for k, v in shell.items())
    assert 300+sum((1-2*(k % 2))*v for k, v in shell.items())//2 == baby['Moonshine_weight_two_trace_of_lift'] == 4372
    # Rebuild the SO(5) sign model via subsets, independently of the producer.
    even = [sum(1 << i for i in subset) for size in (0, 2, 4)
            for subset in combinations(range(5), size)]
    zeros = {x for x in even if x.bit_count() in (0, 4)}
    assert set(even) == set(data['SO5_full_sign_space'])
    assert zeros == set(data['SO5_square_zero_set']) and len(zeros) == 6
    assert any(a ^ b not in zeros for a, b in product(zeros, repeat=2))
    for k, inner in data['inner_rank_bounds'].items():
        assert inner+14+(k == 'SI') == 30
    assert all(v+14+1 == 30 for v in data['inner_bounds_with_component_swap'].values())
    assert data['E7_squared_times_E8_anomaly_free_bound']+data['AAI_SO5_image_rank_upper']+14 == 30
    return {'Baby_rank': 14, 'compatible_mixed_pairs_checked_twice': 2403912,
            'compatible_octad_pairs_checked_twice': 303080,
            'weight_two_trace': 4372, 'six_additional_2A_bounds': 30}


def verify_e8_capacities(data):
    reference = Path(data['reference_path'])
    assert hashlib.sha256(reference.read_bytes()).hexdigest() == data['reference_sha256']
    old = {row['family']: row for row in json.loads(reference.read_text())['families']}
    assert {r['family'] for r in data['families']} == set(old) and len(old) == 66
    quadratic = linear = 0
    max_u = max_linear = 0
    for row in data['families']:
        n, values = row['rank'], row['values']
        assert len(values) == 1 << n and values[0] == 0
        assert n == old[row['family']]['rank'] and sum(values) == old[row['family']]['number_2A']
        # Compute ANF by the definition: coefficient at S is the sum on all
        # subsets of S. This differs from the producer's in-place transform.
        degree = 0
        for mask in range(1 << n):
            coefficient = 0
            sub = mask
            while True:
                coefficient ^= values[sub]
                if sub == 0:
                    break
                sub = (sub-1) & mask
            if coefficient:
                degree = max(degree, mask.bit_count())
        assert degree == row['degree'] == old[row['family']]['algebraic_degree']
        if degree <= 2:
            # All polar rows, then complete row span instead of elimination.
            span = {0}
            for i in range(n):
                p = sum((values[(1 << i) ^ (1 << j)] ^ values[1 << i] ^ values[1 << j]) << j
                        for j in range(n))
                span |= {x ^ p for x in span}
            rank = len(span).bit_length()-1
            assert rank % 2 == 0
            u = n-rank//2
            assert u == row['quadratic_capacity_u'] and u <= 5
            max_u = max(max_u, u)
            quadratic += 1
        if degree <= 1:
            assert n <= 5
            max_linear = max(max_linear, n)
            linear += 1
    assert max_u == data['quadratic_u_upper'] == max_linear == data['linear_rank_upper'] == 5
    return {'families_checked': 66, 'quadratic_families': quadratic, 'linear_families': linear,
            'max_quadratic_capacity': max_u, 'max_linear_rank': max_linear}


def verify_reverse_leech(data):
    conway = ROOT/'results/round4_conway/verification.json'
    assert hashlib.sha256(conway.read_bytes()).hexdigest() == data['Conway_certificate_sha256']
    replay = json.loads(conway.read_text())
    margins = [1+replay['plus_max_image_rank_plus_witt'],
               2+replay['defective_mixed_max_image_rank_plus_witt'],
               1+replay['dodecad_line_rank_plus_dimension'],
               1+replay['dodecad_higher_rank_plus_dimension']]
    assert sorted(margins) == sorted(data['Conway_increment_bounds'].values())
    assert max(margins) == 15
    assert {r['k'] for r in data['classes']} == {'IIB', 'IBB', 'BBB', 'AAI', 'AAB', 'SI'}
    for row in data['classes']:
        assert row['spectator_c'] == 24
        assert row['spectator_rank_upper']+max(margins) == row['full_rank_exact'] == 30
    for row in data['sector_labels']:
        i, j = row['i'], row['j']
        assert row['original_quantum'] == 1-2*i and row['reverse_quantum'] == 1-2*j
        assert row['in_reverse_parent_fixed_point'] == (j == 0)
    # Determine every local simple-current orbit in the SI coset. Leech
    # sectors are indexed by 2*i+j; Ising sectors are 0, fermion, spin.
    cweights = [Fraction(0), Fraction(2), Fraction(1), Fraction(3, 2)]
    cdim = [1, 98304, 24, 4096]
    iweights = [Fraction(0), Fraction(1, 2), Fraction(1, 16)]
    local = {(c, s) for c in range(4) for s in range(3)
             if ((c & 1) ^ (c >> 1)) == (s == 2)}
    assert len(local) == 6
    orbits = set()
    for c, s in local:
        other = (c ^ 3, 1-s if s < 2 else 2)
        assert other in local and other != (c, s)
        orbits.add(frozenset([(c, s), other]))
    assert len(orbits) == 3
    minima = {}
    for orbit in orbits:
        w = min(cweights[c]+iweights[s] for c, s in orbit)
        dim = sum(cdim[c] for c, s in orbit if cweights[c]+iweights[s] == w)
        minima[str(w)] = dim
    assert minima == {r['lowest_weight']: r['lowest_dimension'] for r in data['SI_coset_modules']}
    assert minima == {'0': 1, '1/2': 1, '17/16': 24}
    terms = data['SI_independent_rank_terms']
    assert sum(terms['inner']) == 14 and sum(terms['outer']) == 16
    return {'remaining_2B_bounds': 6, 'Leech_orbifold_increment_bound': 15,
            'SI_local_induction_orbits': 3, 'SI_coset_lowest_weights_and_dimensions': minima,
            'SI_second_rank_bound': 30,
            'scope': 'The inverse-lifting kernel and intrinsic-Ising proofs are mathematical arguments in the report; finite inputs checked here'}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    path = ROOT/'results/orbifold_round4.json'
    data = json.loads(path.read_text())
    results = {'status': 'PASS', 'environment': os.environ['CONDA_PREFIX'],
               'canonical_extension': verify_quadratics(data['canonical_extension']),
               'mixed': verify_mixed(data['mixed']),
               'new_exclusions': verify_new_exclusions(data),
               'Baby_exclusions': verify_baby(data['Baby_exclusions']),
               'E8_capacities': verify_e8_capacities(data['E8_quadratic_capacities']),
               'reverse_Leech_exclusions': verify_reverse_leech(data['reverse_Leech_exclusions']),
               'mixed_lower_bounds': verify_lower_bounds(data['mixed_rank30_lower_bounds']),
               'neighbours': [verify_neighbour(row) for row in data['unbounded_increase']['examples']],
               'spin_witnesses': [verify_spin(row) for row in data['unbounded_increase']['target_witnesses']],
               'artifact_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
               'scope': 'Arithmetic checks pass; all fifteen formerly unresolved mixed classes have exact rank 30; all 23 mixed classes excluded'}
    (ROOT/'results/orbifold_round4_verification.json').write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
