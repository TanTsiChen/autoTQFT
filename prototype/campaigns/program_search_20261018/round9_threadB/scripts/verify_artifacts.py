"""Independent arithmetic cross-checks and deliverable consistency checks."""
from pathlib import Path
from fractions import Fraction
import hashlib
import json
import os
import re
import sympy as sp

ROOT=Path(__file__).resolve().parents[1]

def read(name): return json.loads((ROOT/'results'/name).read_text())

def main():
    assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev'
    cards=(ROOT/'CARDS.md').read_text()
    ids=re.findall(r'^## (B9\d\d) ',cards,re.M)
    assert ids==[f'B9{i:02d}' for i in range(1,14)]
    assert cards.count('**WHY IT MATTERS.**')==13
    assert '**Novelty / validity.** Pending' not in cards
    assert not (ROOT/'FLAGSHIP.tex').exists()
    assert len((ROOT/'FINAL.txt').read_text())<4000
    # Independent divisor inversion from the analytic trace formula.
    c=read('spin_certificates.json')['B902']
    traces={1:8**5,2:17*16**5,4:25*32**5,8:64**5,16:81*64**5}
    cycles={d:sum(int(sp.mobius(d//e))*traces[e] for e in sp.divisors(d))//d
            for d in (1,2,4,8,16)}
    assert {int(k):v for k,v in c['permutation_cycles'].items()}==cycles
    assert sum(d*n for d,n in cycles.items())==c['rank']==81*64**5
    assert c['global_dimension']==256*64**5
    assert sum((-1)**e*n for e,n in enumerate(c['dimension_squared_multiplicities']))==0
    # Independent eigenspace obstruction: no nonzero zero of x^2+y^2 over F3.
    assert [(a,b) for a in range(3) for b in range(3) if (a*a+b*b)%3==0]==[(0,0)]
    boundary=read('symmetric_boundary.json')
    assert (boundary['all_two_dimensional_subspaces'],boundary['lagrangians'],boundary['invariant_lagrangians'])==(130,8,0)
    # Character averaging c=8; the first exclusion is n=6.
    assert Fraction(248-8*(2**5-1),2**5)==0
    assert Fraction(248-8*(2**6-1),2**6)==-4
    groups=read('groups.json')
    assert groups['coverage']['records']==166
    assert groups['coverage']['abelian_isomorphism_types_order_le_60']==102
    assert len(read('cyclic_twisted_doubles.json'))==78
    assert len(read('binary_twisted_doubles.json'))==128
    for r in groups['records']:
        assert sum(int(d)*n for d,n in r['T_cycle_counts'].items())==r['double_rank']
        assert sum(r['element_order_histogram'].values())==r['order']
        assert r['double_rank']>=r['B908_electric_rank_floor']
    ex=read('exotic_controls.json')
    assert ex['extended_Haagerup']['all_higher_Gauss_sums_positive']
    files={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
           for p in sorted((ROOT/'results').glob('*.json')) if p.name!='verification.json'}
    result={'status':'PASS','environment':os.environ['CONDA_DEFAULT_ENV'],
            'card_count':len(ids),'flagship_created':False,
            'final_message_characters':len((ROOT/'FINAL.txt').read_text()),
            'results_sha256':files}
    (ROOT/'results/verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='results_sha256'}))

if __name__=='__main__':main()
