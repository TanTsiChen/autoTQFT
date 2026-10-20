"""Exact certificates for D4 E7^4 full-group ranks, including coupled triality."""
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def rank(words):
    pivots = {}
    for w in words:
        while w:
            k = w.bit_length()-1
            if k in pivots:
                w ^= pivots[k]
            else:
                pivots[k] = w
                break
    return len(pivots)


def pi(x):
    assert x.bit_count()%2 == 0
    return (((x>>1)^(x>>3))&1) | ((((x>>2)^(x>>3))&1)<<1)


def pairing(x,a,y,b):
    return ((x&y).bit_count()+((a&1)*((b>>1)&1))+(((a>>1)&1)*(b&1)))%2


def glue_certificate():
    code = {(x,pi(x)) for x in range(16) if x.bit_count()%2 == 0}
    perpendicular = {(x,a) for x,a in product(range(16),range(4))
                     if all(pairing(x,a,y,b) == 0 for y,b in code)}
    assert perpendicular == code
    assert {(x,a) for x,a in code if not a} == {(0,0),(15,0)}
    norms = Counter(3*x.bit_count()//2+(1 if a else 0) for x,a in code)
    assert norms == {0:1,4:6,6:1}
    def permute(x,p):
        return sum(((x>>i)&1)<<p[i] for i in range(4))
    trialities = [dict(zip((0,1,2,3),(0,)+p)) for p in permutations((1,2,3))]
    coupled = []
    for p in permutations(range(4)):
        allowed = [tau for tau in trialities if {(permute(x,p),tau[a]) for x,a in code} == code]
        assert len(allowed) == 1
        coupled.append(dict(exceptional_permutation=list(p),triality=[allowed[0][i] for i in range(4)]))
    assert sum(row['triality'] == list(range(4)) for row in coupled) == 4
    return dict(glue=sorted(code),glue_rank=3,glue_minimum_norm_histogram=dict(norms),
                residual_center_rank=3,center_relation=15,
                full_component_group='S4 with forced quotient triality S3',
                coupled_actions=coupled,independent_trialities=0)


def square_certificate():
    n = 4
    words = {a:sum(((a&x).bit_count()%2)<<x for x in range(16)) for a in range(1,16)}
    forms = {0:()}
    forms.update({w:(a,) for a,w in words.items()})
    for a,b in combinations(words,2):
        forms[words[a]|words[b]] = (a,b)
    histogram = Counter()
    worst = -10
    count = 0
    all_one = 65535
    for a,b,c in product(forms,repeat=3):
        d = a^b^c
        if d not in forms:
            continue
        q = (a,b,c,d)
        t = rank(v for w in q for v in forms[w])
        derivative = rank(all_one^w for w in q)
        assert t <= 4 and t-derivative <= 2
        histogram[t-derivative] += 1
        worst = max(worst,t-derivative)
        count += 1
    # The formerly obstructing tuple has common-zero codimension four.
    q = words[1]|words[2]
    r = words[4]|words[8]
    assert rank((1,2,4,8)) == 4 and rank((all_one^q,all_one^r)) == 2
    return dict(ambient_dimension=n,OR_forms=len(forms),ordered_square_tuples=count,
                support_minus_derivative_histogram=dict(histogram),max_support_minus_derivative=worst,
                independent_duplicate_pair=dict(t=4,d=2,net_cost=2))


def capacities():
    models = []
    for f in (0,2,4):
        for k in range(f+1):
            n = f-k
            bound = 3*k+2*n+3*(n+1)//2
            assert bound <= 7*f//2+1
            models.append(dict(fixed_E7=f,T_models=k,N_models=n,
                               pure_OR_blocks=n+1,center_quotient_linear_capacity=bound))
    profiles = []
    for sizes,p in [((1,1,1,1),0),((2,1,1),1),((2,2),2),((4,),2)]:
        f = sizes.count(1)
        q = len(sizes)-f
        quotient = 7*f//2+1+6*q
        bound = quotient+5+p
        assert bound <= 20
        profiles.append(dict(orbit_sizes=sizes,f=f,q=q,permutation_rank_upper=p,
                             quotient_capacity=quotient,full_rank_upper=bound))
    return models,profiles


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    prior = json.loads((ROOT/'results/neighbours_round5.json').read_text())
    records = []
    for row in prior['E8_all_involution_classes']:
        if (row['swaps'],row['A_type_one'],row['B_type_zero']) != (0,4,0):
            continue
        c,u = row['c'],row['identity_factors']
        assert c == 32+8*u and row['attained_rank'] == 20+5*u
        records.append(dict(class_id=f'E8(t={c//8};p=0,a=4,b=0,i={u})',c=c,
                            base_rank=5*c//8,full_rank_exact=20+5*u,gain_bound=0,
                            verdict='excluded; exact full-group rank',
                            certificate='round6_e8_d4.tex: center-sensitive cover capacity, square-function bound, and coupled triality/permutations'))
    assert len(records) == 4
    records.sort(key=lambda r:-r['c'])
    models,profiles = capacities()
    sources = ['round6_e8_d4.tex','round6_e8_purea.tex','inputs/K7_REPORT.tex',
               'inputs/COMBINATORIAL_CORE.md','results/neighbours_round5.json']
    out = dict(status='four additional exact full-group exclusions',records=records,
               glue=glue_certificate(),square_functions=square_certificate(),
               center_quotient_capacities=models,permutation_profiles=profiles,
               retained_inputs=['E7 T7/N6 anomaly models and square-zero-subgroup lemma',
                                'Spin8 OR3 plus two-center anomaly model',
                                'binary master bound and hyperbolic absorption',
                                'lattice glue and full affine-group reconstruction'],
               source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources})
    (ROOT/'results/round6_e8_d4.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',new_exact_classes=4,square_functions=out['square_functions'],
                         component_actions=24,permutation_profiles=4),indent=2))


if __name__ == '__main__':
    main()
