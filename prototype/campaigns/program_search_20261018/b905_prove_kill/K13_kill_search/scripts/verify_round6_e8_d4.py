"""Independent D4 E7^4 audit: rational glue, Boolean zero sets, all S4 images.

No producer imports.  The square-function test is repeated in dimension five
and computes common-zero codimensions directly, not from stored supports.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import factorial
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def rank(vectors):
    rows = list(vectors)
    out = 0
    while any(rows):
        pivot = max(rows)
        rows.remove(pivot)
        bit = pivot.bit_length()-1
        rows = [x^pivot if x>>bit&1 else x for x in rows]
        out += 1
    return out


def verify_glue(data):
    lam = [Fraction(1,2),Fraction(1,2),Fraction(1)]+[Fraction(0)]*5
    exceptional_pairing = sum(x*x for x in lam)%1
    assert exceptional_pairing == Fraction(1,2)
    reps = {0:[Fraction(0)]*4,1:[Fraction(1)]+[Fraction(0)]*3,
            2:[Fraction(1,2)]*4,3:[Fraction(-1,2)]+[Fraction(1,2)]*3}
    pairs = {(a,b):sum(x*y for x,y in zip(reps[a],reps[b]))%1
             for a,b in product(range(4),repeat=2)}
    mapping = {0:0,15:0,3:1,12:1,5:2,10:2,9:3,6:3}
    code = set(mapping.items())
    perp = {(x,a) for x,a in product(range(16),range(4))
            if all((exceptional_pairing*(x&y).bit_count()+pairs[a,b])%1 == 0 for y,b in code)}
    assert perp == code == {tuple(p) for p in data['glue']['glue']}
    norm_counts = Counter(Fraction(3,2)*x.bit_count()+sum(t*t for t in reps[a]) for x,a in code)
    assert norm_counts == {0:1,4:6,6:1}
    recovered = {}
    for sigma in permutations(range(4)):
        images = {}
        for x,a in code:
            new_x = sum(((x>>i)&1)<<sigma[i] for i in range(4))
            image = mapping[new_x]
            assert a not in images or images[a] == image
            images[a] = image
        recovered[sigma] = tuple(images[i] for i in range(4))
    expected = {tuple(row['exceptional_permutation']):tuple(row['triality'])
                for row in data['glue']['coupled_actions']}
    assert recovered == expected
    assert Counter(recovered.values()) == {tau:4 for tau in recovered.values()}
    return dict(rational_annihilator_order=len(perp),coupled_component_actions=len(recovered),
                triality_kernel_order=sum(tau == tuple(range(4)) for tau in recovered.values()))


def square_families(n):
    linear = [sum(((a&x).bit_count()%2)<<x for x in range(1<<n)) for a in range(1,1<<n)]
    forms = sorted({0,*linear,*(a|b for a,b in combinations(linear,2))})
    allowed = set(forms)
    ones = (1 << (1 << n))-1
    tuples = ordered = 0
    histogram = Counter()
    for a,b,c in combinations_with_replacement(forms,3):
        d = a^b^c
        if d < c or d not in allowed:
            continue
        values = (a,b,c,d)
        zeros = (1 << n)-(a|b|c|d).bit_count()
        assert zeros > 0 and zeros&(zeros-1) == 0
        t = n-(zeros.bit_length()-1)
        r = rank(ones^q for q in values)
        assert t <= 4 and t-r <= 2
        multiplicity = factorial(4)
        for count in Counter(values).values():
            multiplicity //= factorial(count)
        histogram[t-r] += multiplicity
        ordered += multiplicity
        tuples += 1
    return dict(ambient_dimension=n,OR_forms=len(forms),unordered_tuples=tuples,
                ordered_tuples=ordered,histogram=dict(histogram))


def permutation_groups(data):
    identity = tuple(range(4))
    compose = lambda a,b:tuple(a[i] for i in b)
    involutions = [p for p in permutations(range(4)) if p != identity and compose(p,p) == identity]
    groups = {frozenset((identity,))}
    for a in involutions:
        groups.add(frozenset((identity,a)))
    for a,b in combinations(involutions,2):
        if compose(a,b) == compose(b,a):
            groups.add(frozenset((identity,a,b,compose(a,b))))
    assert len(groups) == 14
    maxima = {}
    profiles = Counter()
    for group in groups:
        unused = set(range(4))
        sizes = []
        while unused:
            point = min(unused)
            orbit = {g[point] for g in group}
            unused -= orbit
            sizes.append(len(orbit))
        sizes = tuple(sorted(sizes,reverse=True))
        f = sizes.count(1)
        q = len(sizes)-f
        p = len(group).bit_length()-1
        bound = (7*f//2+1+6*q)+3+2+p
        assert bound <= 20
        maxima[sizes] = max(maxima.get(sizes,0),bound)
        profiles[sizes] += 1
    for row in data['permutation_profiles']:
        sizes = tuple(row['orbit_sizes'])
        assert maxima[sizes] == row['full_rank_upper']
    return dict(elementary_S4_groups=len(groups),orbit_profile_multiplicities={str(k):v for k,v in profiles.items()},
                worst_bounds={str(k):v for k,v in maxima.items()})


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    artifact = ROOT/'results/round6_e8_d4.json'
    data = json.loads(artifact.read_text())
    for name,digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    original = json.loads((ROOT/'results/neighbours_round5.json').read_text())
    expected = {(r['c'],r['identity_factors']) for r in original['E8_all_involution_classes']
                if (r['swaps'],r['A_type_one'],r['B_type_zero']) == (0,4,0)}
    assert expected == {(r['c'],(r['c']-32)//8) for r in data['records']}
    assert len(data['records']) == 4
    assert all(r['full_rank_exact'] == r['base_rank'] == 5*r['c']//8 for r in data['records'])
    small,large = square_families(4),square_families(5)
    assert small['ordered_tuples'] == data['square_functions']['ordered_square_tuples']
    assert {str(k):v for k,v in small['histogram'].items()} == data['square_functions']['support_minus_derivative_histogram']
    for row in data['center_quotient_capacities']:
        f,k,n = row['fixed_E7'],row['T_models'],row['N_models']
        assert f == k+n and row['pure_OR_blocks'] == n+1
        restored_sign_bound = (5*(n+1))//2
        pure_or_bound = restored_sign_bound-(n+1)
        capacity = pure_or_bound+2*n+3*k
        assert capacity == row['center_quotient_linear_capacity'] <= 7*f//2+1
    output = dict(status='PASS',environment=os.environ['CONDA_PREFIX'],new_exact_classes=4,
                  rational_glue=verify_glue(data),square_checks=[small,large],
                  permutations=permutation_groups(data),
                  artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
                  proof_sha256=hashlib.sha256((ROOT/'round6_e8_d4.tex').read_bytes()).hexdigest(),
                  dependency_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                      for name in ('round6_e8_d4.tex','scripts/round6_e8_d4.py',
                                   'scripts/verify_round6_e8_d4.py')},
                  scope='Independent finite checks; compact-group and master-bound inputs remain explicit')
    (ROOT/'results/round6_e8_d4_verification.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))


if __name__ == '__main__':
    main()
