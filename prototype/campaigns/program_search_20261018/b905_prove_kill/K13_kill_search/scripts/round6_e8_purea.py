"""Pure A^6 full-group proof certificates, including every permutation profile.

No closure is inferred from the finite OR-function calculation alone; the
central quotient, lifting derivatives, and linear capacities are proved in
round6_e8_purea.tex.  The pure A^8 quotient is intentionally not included.
"""
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def rank(vectors):
    pivots = {}
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            if p in pivots:
                v ^= pivots[p]
            else:
                pivots[p] = v
                break
    return len(pivots)


def linear_word(a, n):
    return sum(((x & a).bit_count() % 2) << x for x in range(1 << n))


def or_forms(n):
    out = {0: ()}
    lines = {a: linear_word(a, n) for a in range(1, 1 << n)}
    for a, word in lines.items():
        out[word] = (a,)
    for a, b in combinations(lines, 2):
        out[lines[a] | lines[b]] = (a, b)
    return out


def form_kind(word, n):
    value = lambda x: (word >> x) & 1
    rows = [sum((value((1 << i) ^ (1 << j)) ^ value(1 << i)
                 ^ value(1 << j)) << j for j in range(n)) for i in range(n)]
    polar = rank(rows)
    if polar == 0:
        assert word
        return 'linear'
    radical = [x for x in range(1 << n)
               if all((x & row).bit_count() % 2 == 0 for row in rows)]
    if any(value(x) for x in radical):
        assert polar == 2
        return 'rank2_defective'
    if polar == 2:
        return 'rank2_hyperbolic' if word.bit_count() == (1 << (n - 2)) else 'rank2_anisotropic'
    assert polar == 4 and word.bit_count() == 6 * (1 << (n - 4))
    return 'rank4_hyperbolic'


def pair_certificate():
    n = 4
    forms = or_forms(n)
    all_one = (1 << (1 << n)) - 1
    lambdas = {a ^ b for a, b in combinations(forms, 2)}
    histogram = Counter()
    profile_histogram = Counter()
    maxima = {}
    subsets = 0
    for lam in sorted(lambdas):
        kind = form_kind(lam, n)
        candidates = [q for q in forms if q ^ lam in forms]
        histogram[kind] += 1
        profile_histogram[len(candidates)] += 1
        worst = 0
        for selection in range(1, 1 << len(candidates)):
            chosen = [q for j, q in enumerate(candidates) if selection >> j & 1]
            h = rank(v for q in chosen for v in forms[q])
            d = rank(all_one ^ q ^ lam for q in chosen)
            assert h - d <= 2
            worst = max(worst, h - d)
            subsets += 1
        maxima[kind] = max(maxima.get(kind, 0), worst)
    return dict(ambient_dimension=n,or_forms=len(forms),nonzero_differences=len(lambdas),
                difference_types=dict(histogram),candidate_family_sizes=dict(profile_histogram),
                all_nonempty_subfamilies_checked=subsets,max_support_minus_function_rank=maxima)


def glue_certificate():
    mask = 63
    transform = lambda x: x ^ (mask if x.bit_count() % 2 else 0)
    glue = [(x, transform(x)) for x in range(64)]
    assert all(transform(transform(x)) == x for x in range(64))
    assert all((x.bit_count() * 3 + y.bit_count()) % 4 == 0 for x, y in glue)
    assert all(((x & a).bit_count() + (y & b).bit_count()) % 2 == 0
               for x, y in glue for a, b in glue)
    def permute(x, p):
        return sum(((x >> i) & 1) << p[i] for i in range(6))
    relative = []
    for p in permutations(range(6)):
        if all((x, permute(y,p)) in glue for x,y in glue):
            relative.append(p)
    assert relative == [tuple(range(6))]
    return dict(glue=glue,glue_rank=6,projection_to_su2_centers='isomorphism',
                central_kernel_of_so3_projection='E7_sc^6',
                residual_relative_permutations_checked=720,
                residual_support_preserving_permutations=[list(p) for p in relative],
                full_outer_group='simultaneous S6',quantum_center_word=mask)


def orbit_certificate():
    partitions = [(1,)*6,(2,1,1,1,1),(2,2,1,1),(4,1,1),(2,2,2),(4,2)]
    rows = []
    for sizes in partitions:
        f = sizes.count(1)
        q = len(sizes) - f
        p = sum(s.bit_length()-1 for s in sizes)
        if f == 0:
            row = dict(orbit_sizes=sizes,f=f,q=q,permutation_rank_upper=p,
                       case='global mixed square is zero',full_rank_upper=30)
        else:
            nonzero_restriction = 2 + 9*f//2 + 8*q + p
            zero_restriction = None if not q else 2 + 9*f//2 + 9*q + p
            if f == 2 and zero_restriction is not None:
                zero_restriction = 9*f//2 + 9*q + p
            assert nonzero_restriction <= 30
            assert zero_restriction is None or zero_restriction <= 30
            row = dict(orbit_sizes=sizes,f=f,q=q,permutation_rank_upper=p,
                       nonzero_restricted_square_bound=nonzero_restriction,
                       zero_restricted_nonzero_global_square_bound=zero_restriction,
                       global_zero_square_bound=30,full_rank_upper=30)
        rows.append(row)
    capacities = []
    for f in (0,2,4,6):
        for t in range(f+1):
            n = f-t
            bound = 3*t + (7*n)//2
            assert bound <= 7*f//2
            capacities.append(dict(fixed_factors=f,T_models=t,N_models=n,
                                   quotient_linear_capacity=bound))
    return rows, capacities


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    old = json.loads((ROOT/'results/neighbours_round5.json').read_text())
    records = []
    for row in old['E8_all_involution_classes']:
        if (row['swaps'],row['A_type_one'],row['B_type_zero']) != (0,6,0):
            continue
        c,u = row['c'],row['identity_factors']
        assert c == 48+8*u and row['attained_rank'] == 30+5*u
        records.append(dict(class_id=f'E8(t={c//8};p=0,a=6,b=0,i={u})',
                            c=c,base_rank=5*c//8,full_rank_exact=30+5*u,gain_bound=0,
                            verdict='excluded; exact full-group rank',
                            certificate='round6_e8_purea.tex: invertible central quotient, OR-pair support lemma, and all simultaneous permutations'))
    records.sort(key=lambda r:-r['c'])
    assert len(records) == 3
    orbits, capacities = orbit_certificate()
    sources = ['results/neighbours_round5.json','round6_e8_purea.tex',
               'round6_e8.tex','inputs/K7_REPORT.tex','inputs/COMBINATORIAL_CORE.md']
    out = dict(status='three additional exact full-group exclusions',records=records,
               glue=glue_certificate(),or_pairs=pair_certificate(),
               permutation_profiles=orbits,exceptional_quotient_capacities=capacities,
               scope='Pure A^6 with zero, one, or two E8 spectators; pure A^8 is not covered',
               mathematical_dependencies=['Yu E7 square-zero-subgroup lemma and E7 T7/N6 models',
                   'binary master bound 8(dim P+dim I)<=5N',
                   'regular cyclic-orbifold inverse lifting-square identities',
                   'full E8 tensor-product anomaly bound and ordinary E8 rank nine'],
               source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources})
    (ROOT/'results/round6_e8_purea.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',new_exact_classes=len(records),
                         or_pairs=out['or_pairs'],permutation_profiles=len(orbits)),indent=2))


if __name__ == '__main__':
    main()
