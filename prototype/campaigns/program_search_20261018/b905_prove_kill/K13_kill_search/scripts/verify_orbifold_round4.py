"""Independent round-four arithmetic, without imports from the producer.

The verifier does not purport to prove the missing mixed-group classifications.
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
        assert row['status'] == 'unresolved' and row['full_rank_exact'] is None
    return {'lie_dimension_and_level_accounts': len(rows),
            'full_group_rank_certificates': 0,
            'scope': 'Arithmetic consistency only; the Lie brackets and group identifications are justified in the report'}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    path = ROOT/'results/orbifold_round4.json'
    data = json.loads(path.read_text())
    results = {'status': 'PASS', 'environment': os.environ['CONDA_PREFIX'],
               'canonical_extension': verify_quadratics(data['canonical_extension']),
               'mixed': verify_mixed(data['mixed']),
               'neighbours': [verify_neighbour(row) for row in data['unbounded_increase']['examples']],
               'spin_witnesses': [verify_spin(row) for row in data['unbounded_increase']['target_witnesses']],
               'artifact_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
               'scope': 'Arithmetic checks pass; fifteen mixed full automorphism/rank problems remain open'}
    (ROOT/'results/orbifold_round4_verification.json').write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
