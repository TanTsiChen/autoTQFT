"""Independent formula checks, claim counts, and immutable-input audit."""
from collections import Counter
from math import factorial
import json
import re

from exact_groups import partitions
from run_groups import OUT, ROOT, input_manifest, save


def hook_degree(part):
    lam = sorted(part, reverse=True)
    denominator = 1
    for i,row in enumerate(lam):
        for j in range(row):
            denominator *= row-j+sum(lower>j for lower in lam[i+1:])
    return factorial(sum(lam))//denominator


def main():
    corpus = json.loads((OUT/'group_corpus.json').read_text())
    checks = Counter()
    for row in corpus['records']:
        name,n = row['name'],row['order']
        hist = {int(d):c for d,c in row['dimension_histogram'].items()}
        assert sum(d*d*c for d,c in hist.items()) == n*n
        assert sum(hist.values()) == row['rank_double']
        assert sum(d*d for d in row['irrep_degrees']) == n
        checks['global_dimension_and_character_norm'] += 1
        if re.fullmatch(r'S[2-6]',name):
            m = int(name[1:])
            assert row['irrep_degrees'] == sorted(hook_degree(p) for p in partitions(m))
            checks['independent_symmetric_hook_formula'] += 1
        if name.startswith('Dih('):
            m = int(name[4:-1])
            assert row['rank_double'] == ((m*m+7)//2 if m % 2 else m*m//2+14)
            checks['dihedral_closed_form'] += 1
        if name.startswith('Dic('):
            m = int(name[4:-1])
            assert row['irrep_degrees'] == [1]*4+[2]*(m-1)
            assert row['rank_double'] == 2*m*m+14
            checks['dicyclic_closed_form'] += 1
        if name.startswith('AGL(1,'):
            q = int(name[6:-1])
            assert row['irrep_degrees'] == sorted([1]*(q-1)+[q-1])
            assert row['rank_double'] == q*q-q+2
            checks['affine_closed_form'] += 1
    before = json.loads((OUT/'input_hashes_before.json').read_text())
    after = input_manifest()
    assert before == after, 'Read-only inputs changed'
    save('input_hashes_after.json',after)
    cards = re.findall(r'^## (D\d+) .* — (REFUTED|KNOWN|TRIVIAL|SURVIVES)$',
                       (ROOT/'CARDS.md').read_text(),re.M)
    assert len(cards) == 16 and len({x for x,y in cards}) == 16
    verdicts = dict(Counter(v for _,v in cards))
    assert verdicts == {'REFUTED':13,'TRIVIAL':1,'KNOWN':2}
    twist = json.loads((OUT/'twisted_cyclic.json').read_text())
    mag = twist['magnetic_descent']
    result = {'status':'passed','independent_formula_checks':dict(checks),
        'cards':dict(cards),'verdict_counts':verdicts,
        'input_files_unchanged':len(before),'group_presentations':len(corpus['records']),
        'group_presentations_order_at_most_60':sum(r['order']<=60 for r in corpus['records']),
        'distinct_group_isomorphism_classes':'not computed; only abelian subcorpus exhaustive',
        'twisted_cyclic_doubles':len(twist['doubles']),'magnetic_subgroup_tests':len(mag),
        'restriction_trivial_but_descent_impossible':sum(r['restriction_zero'] and not r['inflated_from_quotient'] for r in mag),
        'wall_records':len(json.loads((OUT/'wall_corpus.json').read_text())),
        'sequential_records':len(json.loads((OUT/'sequential_condensations.json').read_text())),
        'survivor_gauntlet':'none; no PASS certificate issued',
        'literature_novelty':'not certified; external retrieval failed'}
    save('audit.json',result)
    save('parametric_formulas.json',{
        'Dih(m)_double_rank':{'m_odd':'(m^2+7)/2','m_even':'m^2/2+14'},
        'Dic(m)_double_rank':'2*m^2+14',
        'Dic(m)_double_dimensions':'1^8, 2^(2*(m^2-1)), m^8; merge coincident dimensions',
        'AGL(1,q)_double_rank':'q^2-q+2',
        'AGL(1,q)_double_dimensions':'1^(q-1), (q-1)^(q+1), q^((q-1)*(q-2)); merge coincident dimensions',
        'abelian_double':'rank=|G|^2, all dimensions 1',
        'wall_VecG_H':'sum_over_H_conjugacy_orbits k(C_H(g)); dimensions |orbit|*chi(1)',
        'noise_fixed_algebra':'(1/|G|)*sum_h |C_G(h)|^2; contains M_{k(G)}',
        'scope':'Closed forms from class/centralizer structure; compared to exact CRT recovery.'})
    print(json.dumps(result,indent=2))


if __name__ == '__main__': main()
