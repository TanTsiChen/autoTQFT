"""Independent arithmetic audit of the full pure-B neighbour proof.

Imports no producer.  Spin signs are checked as signed permutations and
Pfaffians as perfect-matching signs, independent of dense matrix elimination.
Glue pairings are reconstructed from rational D8 discriminant coordinates.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def identity(n):
    return tuple(range(n)), (1,)*n


def tensor(a,b):
    p,s = a
    q,t = b
    m = len(q)
    return tuple(x*m+y for x in p for y in q), tuple(x*y for x in s for y in t)


def tensor_all(factors):
    answer = identity(1)
    for factor in factors:
        answer = tensor(answer,factor)
    return answer


def compose(a,b):
    p,s = a
    q,t = b
    return tuple(p[j] for j in q), tuple(t[j]*s[q[j]] for j in range(len(q)))


def word(generators,x):
    out = identity(len(generators[0][0]))
    for i,g in enumerate(generators):
        if x >> i & 1:
            out = compose(out,g)
    return out


def matching_pfaffian(a):
    permutation,signs = a
    n = len(permutation)
    matched = set()
    order = []
    result = 1
    for j in range(n):
        if j in matched:
            continue
        i = permutation[j]
        assert i != j and permutation[i] == j and signs[i] == -signs[j]
        lo,hi = sorted((i,j))
        matched.update((lo,hi))
        order.extend((lo,hi))
        result *= signs[hi]
    crossings = sum(order[j] > order[i] for i in range(n) for j in range(i))
    return result * (-1 if crossings % 2 else 1)


def generators(kind,s):
    two = identity(2)
    x = ((1,0),(1,1))
    z = ((0,1),(1,-1))
    j = ((1,0),(1,-1))
    qi = ((1,0,3,2),(1,-1,1,-1))
    qj = ((2,3,0,1),(1,-1,-1,1))
    if kind == 'real_plus':
        return [tensor_all([g if k == i else two for k in range(s)])
                for i in range(s) for g in (x,z)]
    if kind == 'quaternion_minus':
        out = [tensor_all([g]+[two]*(s-1)) for g in (qi,qj)]
        out += [tensor_all([identity(4)]+[g if k == i else two for k in range(s-1)])
                for i in range(s-1) for g in (x,z)]
        return out
    assert kind == 'complex_radical'
    return [tensor_all([g if k == i else two for k in range(s)]+[two])
            for i in range(s) for g in (x,z)] + [tensor_all([two]*s+[j])]


def check_matrices(data):
    checked = twists = 0
    records = []
    for row in data['matrix_checks']:
        kind,s = row['type'],row['s']
        local = generators(kind,s)
        dimension = len(local[0][0])
        multiplicity = 16//dimension
        assert dimension == row['real_irreducible_dimension']
        assert multiplicity == row['multiplicity']
        assert row['compression_d'] == 2**(s+(kind == 'complex_radical'))
        counts = Counter()
        for x in range(1 << len(local)):
            irrep = word(local,x)
            matrix = tensor(identity(multiplicity),irrep)
            square = compose(matrix,matrix)
            assert square[0] == tuple(range(16)) and len(set(square[1])) == 1
            is_complex = square[1][0] == -1
            if is_complex:
                assert matching_pfaffian(matrix) == 1
                counts['square_minus_pfaffian_plus'] += 1
            else:
                trace = sum(matrix[1][i] for i in range(16) if matrix[0][i] == i)
                assert ((16-trace)//2) % 4 == 0
                counts['square_plus'] += 1
            # Independently allow every scalar radical-character sign pattern.
            for mask in range(1 << multiplicity):
                signed = (matrix[0], tuple(value*(-1 if mask >> (i//dimension) & 1 else 1)
                                           for i,value in enumerate(matrix[1])))
                if is_complex:
                    assert matching_pfaffian(signed) == 1
                else:
                    trace = sum(signed[1][i] for i in range(16) if signed[0][i] == i)
                    assert ((16-trace)//2) % 4 == 0
                twists += 1
            checked += 1
        for key,value in counts.items():
            assert row[key] == value
        records.append(dict(type=kind,s=s,**dict(counts)))
    assert checked == 584 and len(records) == 8
    return dict(signed_monomial_words=checked,independent_radical_sign_patterns=twists,
                pfaffian_method='unique perfect matching and crossing parity',models=records)


def binary_rank(words):
    rows = list(words)
    pivots = 0
    while rows:
        maximum = max(rows)
        if maximum == 0:
            break
        bit = maximum.bit_length()-1
        rows.remove(maximum)
        rows = [x ^ maximum if x >> bit & 1 else x for x in rows]
        pivots += 1
    return pivots


def glues(b):
    answer = set()
    for bits in product((0,1),repeat=b):
        if sum(bits) % 2 == 0:
            answer.add(tuple(2*x for x in bits))
        if sum(bits) % 2 == b % 2:
            answer.add(tuple(1+2*x for x in bits))
    return answer


def check_glue(data):
    representatives = {0:[Fraction(0)]*8,
                       1:[Fraction(1)]+[Fraction(0)]*7,
                       2:[Fraction(1,2)]*8,
                       3:[Fraction(-1,2)]+[Fraction(1,2)]*7}
    pair = {(a,b):sum(x*y for x,y in zip(representatives[a],representatives[b]))%1
            for a,b in product(range(4),repeat=2)}
    conformal = {a:sum(x*x for x in representatives[a])/2%1 for a in representatives}
    assert conformal == {0:0,1:Fraction(1,2),2:0,3:0}
    assert set(pair.values()) == {0,Fraction(1,2)}
    def pairing(a,b):
        return sum(pair[x,y] for x,y in zip(a,b))%1
    checked = 0
    for row in data['glue_checks']:
        b = row['b']
        h = glues(b)
        assert len(h) == 1 << b == row['glue_order']
        assert all(sum(conformal[x] for x in a)%1 == 0 for a in h)
        # Compute the annihilator from b independently chosen rational generators.
        basis = [tuple(2 if i in (j,b-1) else 0 for i in range(b)) for j in range(b-1)]
        basis.append(tuple(3 if i == b-1 and b%2 else 1 for i in range(b)))
        equations = []
        for generator in basis:
            equations.append(sum(int(2*pair[1,generator[i]]) << (2*i)
                                 | int(2*pair[2,generator[i]]) << (2*i+1)
                                 for i in range(b)))
        assert binary_rank(equations) == b
        annihilator = {tuple((x >> (2*i)) & 3 for i in range(b))
                       for x in range(1 << (2*b))
                       if all((x & eq).bit_count()%2 == 0 for eq in equations)}
        assert annihilator == h
        assert row['central_kernel_order'] == len(annihilator)
        # Convert coweight labels to spin omega/-1 coordinates and check C_b.
        for local in annihilator:
            volume = sum(((v >> 1)&1) << i for i,v in enumerate(local))
            spin = sum((v&1) << i for i,v in enumerate(local))
            assert spin in (0,(1 << b)-1)
            assert volume.bit_count()%2 == (b*bool(spin))%2
        valid_flips = []
        for flips in range(1 << b):
            image = {tuple(v ^ (1 if flips >> i & 1 and v & 2 else 0)
                           for i,v in enumerate(a)) for a in h}
            if image == h:
                valid_flips.append(flips)
        assert valid_flips == row['diagram_flip_stabilizer'] == [0]
        for i in range(b):
            for local_label,expected_local in ((3,(0,3)),(2,(0,2))):
                vector = tuple(local_label if j == i else 0 for j in range(b))
                fixed = {a for a in h if pairing(a,vector) == 0}
                neighbour = fixed | {tuple(a[j]^vector[j] for j in range(b)) for a in fixed}
                if local_label == 3:
                    expected = set()
                    for rest in glues(b-1):
                        for bit in expected_local:
                            expected.add(rest[:i]+(bit,)+rest[i:])
                else:
                    expected = set(product(expected_local,repeat=b))
                assert neighbour == expected
                checked += 1
        assert row['conjugate_spinor_neighbours_checked'] == b
        assert row['quantum_neighbours_checked'] == b
    return dict(charges_checked=list(range(3,9)),exact_neighbour_identities=checked,
                discriminant_pairing='rational D8 vector and both spinor representatives')


def check_bounds(data):
    numeric = data['numerical_bounds']
    for row in numeric['high_compression']:
        s,e,d = row['s'],row['epsilon'],row['d']
        assert d == 2**(s+e) and 4 <= d <= 16
        assert row['ordinary_projective_bound'] == 2*s+e+16//d-1 <= 8
    for row in numeric['orbit_costs']:
        n,r = row['orbit_size'],row['local_rank']
        assert row['total_cost'] == n-1+r+n.bit_length()-1 <= 5*n == row['budget']
    checks = 0
    for b in range(3,9):
        for k in range(b//2+1):
            for h0 in range(b-2*k+1):
                for h1 in range(k+1):
                    for l in range(h0+h1+1):
                        for p in range(k+1):
                            for e in (0,1):
                                kappa = b-l-e
                                if kappa < 0:
                                    continue
                                bound = p+2*l+e+5*b-k-h0-h1-b+kappa
                                assert bound <= 5*b
                                checks += 1
    # The pair-block anomaly is checked before applying hyperbolic absorption.
    pair_words = 0
    for w in range(1 << 16):
        if w.bit_count()%2:
            continue
        for alpha in (0,1):
            mate = w ^ (65535 if alpha else 0)
            weight = w.bit_count()+mate.bit_count()
            assert weight%4 == 0
            assert (weight//4)%2 == (1-alpha)*((w.bit_count()//2)%2)
            pair_words += 1
    return dict(low_profile_inequalities=checks,pair_block_anomaly_words=pair_words)


def check_mixed(data):
    row = data['realized_reverse_defect']
    # A different quotient section uses e_i+e_15, i=0,...,13.
    basis = [(1 << i)|(1 << 15) for i in range(14)]
    q = lambda word:(word.bit_count()//2)%2
    polar = lambda x,y:q(x^y)^q(x)^q(y)
    work = basis[:]
    arf = pairs = 0
    while work:
        a = work.pop()
        i = next(i for i,b in enumerate(work) if polar(a,b))
        b = work.pop(i)
        arf ^= q(a)&q(b)
        work = [v ^ (a if polar(v,b) else 0) ^ (b if polar(v,a) else 0) for v in work]
        pairs += 1
    assert pairs == 7 and arf == 0
    counts = Counter()
    for weight in range(15):
        value = ((weight+(weight%2))//2)%2
        counts[value] += comb(14,weight)
    assert counts == {0:8256,1:8128}
    assert row['polar_rank'] == 2*pairs and row['zero_values'] == counts[0]
    assert row['one_values'] == counts[1]
    assert row['core_rank'] == 14+3 == 17
    assert row['canonical_inverse_rank'] == 1+17-7 == 11
    assert row['c40_rank'] == 22 and row['c40_canonical_inverse_rank'] == 16
    # Four diagonal D8 lifts have 2||h||^2 = m; independent vector-center
    # shifts change that number by an even integer in each selected block.
    for m in range(0,17,2):
        h = [Fraction(1,2)]*(m//2)+[Fraction(0)]*(8-m//2)
        for center in range(8):
            total = Fraction(0)
            for block in range(4):
                shifted = h[:]
                if block < 3 and center >> block & 1:
                    shifted[0] += 1
                total += 2*sum(x*x for x in shifted)
            assert total.denominator == 1 and int(total)%2 == 0
    return dict(witt_pairs=pairs,arf=arf,value_counts=dict(counts),
                realized_rank=17,canonical_inverse_rank=11,
                anomaly_check='exact rational torus norm for every even sign weight and center pattern')


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    artifact = ROOT/'results/round6_pure_b.json'
    data = json.loads(artifact.read_text())
    assert data['producer_sha256'] == hashlib.sha256((ROOT/'scripts/round6_pure_b.py').read_bytes()).hexdigest()
    old = json.loads((ROOT/'results/neighbours_round5.json').read_text())
    expected = {(r['c'],r['B_type_zero'],r['identity_factors'])
                for r in old['E8_all_involution_classes']
                if r['swaps'] == r['A_type_one'] == 0 and r['B_type_zero'] >= 3}
    actual = {(r['c'],r['B_type_zero'],r['identity_factors']) for r in data['records']}
    assert expected == actual and len(actual) == 18
    assert all(r['full_rank_exact'] == r['base_rank'] == 5*r['c']//8 for r in data['records'])
    output = dict(status='PASS',environment=os.environ['CONDA_PREFIX'],new_exact_classes=18,
                  matrix_checks=check_matrices(data),glue_checks=check_glue(data),
                  numerical_checks=check_bounds(data),mixed_defect=check_mixed(data),
                  artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
                  dependency_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
                                     for p in ['round6_pure_b.tex','inputs/K10_REPORT.tex',
                                               'inputs/COMBINATORIAL_CORE.md']},
                  scope='Independent finite arithmetic checks; full structural proof separately reviewed')
    (ROOT/'results/round6_pure_b_verification.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))


if __name__ == '__main__':
    main()
