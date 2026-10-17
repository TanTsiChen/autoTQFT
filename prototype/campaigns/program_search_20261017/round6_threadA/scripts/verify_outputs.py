"""Final artifact consistency and provenance checks, in exact arithmetic."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re
import sys
import sympy as sp
from exact_groups import hist_stats

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'


def read(name):
    return json.loads((OUT/name).read_text())


def main():
    ledger=(ROOT/'CARDS.md').read_text()
    cards=read('cards.json')
    assert len(cards)==19
    assert len({c['id'] for c in cards})==19
    for card in cards:
        line=next(x for x in ledger.splitlines() if x.startswith('## '+card['id']+' '))
        assert card['verdict'] in line
    assert Counter(c['verdict'] for c in cards)=={'REFUTED':16,'TRIVIAL':2,'UNRESOLVED':1}
    for filename in re.findall(r'`(?:results/)?([A-Za-z_0-9]+\.json)`',ledger):
        assert (OUT/filename).is_file(),filename
    cov=read('coverage.json')
    groups=read('groups.json')
    assert len(groups)==cov['explicit_group_presentations']==306
    assert sum(r['order']<=60 for r in groups)==cov['explicit_presentations_order_at_most_60']==296
    for row in groups:
        assert row['associativity_exhaustively_checked']
        assert row['rank_double_independently_counted']
        assert hist_stats(row['degrees_rep'])['dimension']==row['order']
        assert hist_stats(row['degrees_double'])['dimension']==row['order']**2
        assert row['rank_double']*row['order']==row['pairwise_commuting_triples']
    for filename,key,expected in [('walls.json','electric_walls',163),
         ('magnetic_walls.json','magnetic_walls',31),('condensations.json','sequential_condensations',517),
         ('mckay.json','mckay_checks',15)]:
        assert len(read(filename))==cov[key]==expected
    assert len(read('ring_checks.json'))==115
    assert read('ring_counts.json')['integral']==28
    assert len(read('twisted_cyclic.json'))==136
    assert len(read('twisted_abelian.json'))==21
    product=read('mixed_products.json')
    assert product['unique_prime_support_patterns']==92
    assert product['unordered_pair_tests_including_self']==4278
    assert all(c['two_cover'] is not None for c in product['two_cover_certificates'])
    current={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted((ROOT/'inputs').rglob('*')) if p.is_file()}
    assert current==read('input_hashes.json')
    # Exact card arithmetic and exception identities, independent of display strings.
    assert sp.Rational(3,4)>sp.Rational(5,8)
    assert sp.Rational(5,9)-sp.Rational(1,2)==sp.Rational(1,18)
    assert sp.Rational(11,32)==sp.Rational(22,64)
    val=705-220*sp.sqrt(5)
    assert sp.expand(val**2-1410*val+255025)==0
    assert val.is_integer is False
    proof=(ROOT/'FLAGSHIP.tex').read_text()
    assert proof.count('\\begin{document}')==proof.count('\\end{document}')==1
    labels=set(re.findall(r'\\label\{([^}]+)\}',proof))
    refs=set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',proof))
    assert refs<=labels,refs-labels
    stack=[]
    for match in re.finditer(r'\\(begin|end)\{([^}]+)\}',proof):
        action,env=match.groups()
        if action=='begin':
            stack.append(env)
        else:
            assert stack and stack.pop()==env,(action,env)
    assert not stack
    level=0
    for brace in re.finditer(r'(?<!\\)[{}]',proof):
        level+=1 if brace.group()=='{' else -1
        assert level>=0
    assert level==0
    output={'status':'PASS','python':sys.version.split()[0],'sympy':sp.__version__,
        'cards':19,'verdicts':dict(Counter(c['verdict'] for c in cards)),
        'explicit_group_presentations':306,'electric_walls':163,'magnetic_walls':31,
        'sequential_condensations':517,'mixed_product_tests':4278,
        'cyclic_twists':136,'type_III_spectra':21,'rings':115,
        'inputs_unchanged':True,'input_files':24,'survives_claimed':False,
        'full_smallgroups_gauntlet_completed':False,'fresh_literature_retrievals_succeeded':0,
        'tex_static_validation':'balanced environments, braces, cross-references',
        'pdf_compilation':'MiKTeX produced no output/log; interrupted; no successful PDF build claimed'}
    (OUT/'final_verification.json').write_text(json.dumps(output,indent=2,sort_keys=True)+'\n')
    print(json.dumps(output,indent=2))


if __name__=='__main__':
    main()
