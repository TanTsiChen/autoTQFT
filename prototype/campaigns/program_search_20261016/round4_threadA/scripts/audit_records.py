"""Save arithmetic witnesses, literature provenance, and artifact validation."""
from functools import reduce
from math import gcd, prod
from pathlib import Path
import hashlib
import json
import re
import sys
from search import ROOT, OUT, save, hook_degree, partitions


def arithmetic():
    profiles={
        'Rep(S3)':[1,1,2],
        'Rep(A4)':[1,1,1,3],
        'Rep(S4)':[1,1,2,3,3],
        'Rep(A5)':[1,3,3,4,5],
        'Rep(SL(2,3))':[1,1,1,2,2,2,3],
        'Rep(PSL(2,7))':[1,3,3,6,7,8],
    }
    for q in [3,4,5,7,8,9,11,13,16,17,19,23,25,27,29,31]:
        profiles[f'Rep(AGL(1,{q}))']=[1]*(q-1)+[q-1]
    for n in range(2,13):
        profiles[f'Rep(S{n})']=[hook_degree(p) for p in partitions(n)]
    rows=[]
    for name,dims in profiles.items():
        D=sum(d*d for d in dims)
        g=dims.count(1)
        noninv=[d for d in dims if d>1]
        s=reduce(gcd,noninv) if noninv else None
        d=max(dims)
        assert s is None or g%s==0
        assert not noninv or D>=d*d+d
        rows.append(dict(category=name,dimensions=dims,dimension=D,invertibles=g,
                         noninvertible_gcd=s,largest=d,largest_gap=D-d*d,
                         square_divisibility_failures=[a for a in dims if D%(a*a)]))
    cyclic=[]
    for n in range(1,21):
        for t in range(n):
            untwisted=sum(n%d==0 for d in range(1,n+1))
            twisted=sum(n%d==0 and t%d==0 for d in range(1,n+1))
            assert twisted<=untwisted
            cyclic.append(dict(order=n,twist=t,boundaries=twisted,
                                untwisted_boundaries=untwisted))
    save('arithmetic_cards.json',dict(representation_profiles=rows,
         cyclic_boundary_twists=cyclic,
         subgroup_bound_counterexample=dict(group='C2^2',subgroups=5,boundaries=6),
         submultiplicativity_counterexample=dict(one_layer=2,two_layers=6),
         minimal_extension_counterexample=dict(input='sVec',input_rank=2,
                                               extension_ranks=[3,4],extension_dimensions=[4,4])))


def literature():
    base=Path('$AUTOTQFT_WORK/multiplicity-budget/aristotle/papers')
    sources=[
        ('1910.12059',base/'x_1910.12059/Adv-Final-06292021.tex',
         'Introduction, coefficient bounds, integral classification and dimension-7224 nonsimple table'),
        ('2102.13239',base/'x_2102.13239/main.tex',
         'Coefficient bound, positivity theorem, Section 5 Isaacs/Frobenius and extended-Haagerup remarks'),
        ('1208.1500',base/'EvansGannon_1208.1500.tex',
         'Targeted near-group passages and searches'),
        ('1512.04288',base/'Izumi_1512.04288.tex',
         'Targeted near-group passages and searches'),
        ('1906.07397',base/'GrossmanIzumi_1906.07397.tex',
         'Introduction and exceptional-family discussion; searches'),
        ('2609.25185',base/'HaagerupIzumi_2609.25185.tex',
         'Targeted rank/dimension/exponential searches; input exemplar supplies the existence context'),
    ]
    patterns=[r'rank[- ]?finit',r'Fibonacci',r'exponential',
              r'bound.{0,60}dimension',r'dimension.{0,60}bound',
              r'7224',r'extended.{0,4}Haagerup']
    rows=[]
    for arxiv,path,inspected in sources:
        if not path.exists():
            rows.append(dict(arxiv=arxiv,path=str(path),status='UNAVAILABLE_ON_REPLAY'))
            continue
        data=path.read_bytes()
        lines=data.decode(errors='replace').splitlines()
        hits={pattern:[i+1 for i,line in enumerate(lines) if re.search(pattern,line,re.I)]
              for pattern in patterns}
        rows.append(dict(arxiv=arxiv,url='https://arxiv.org/abs/'+arxiv,path=str(path),
                         sha256=hashlib.sha256(data).hexdigest(),lines=len(lines),
                         searched_patterns=hits,selected_passages_inspected=inspected,
                         grade='LOCAL_PRIMARY_SOURCE_TARGETED_CHECK_NOT_EXHAUSTIVE'))
    save('literature.json',dict(date='2026-10-16',sources=rows,
         external_attempts=[
             dict(tool='curl',url='https://arxiv.org/abs/1208.1500',
                  result='Could not resolve host: arxiv.org'),
             dict(tool='cua_repl Chrome',query='fusion category number module categories bound dimension',
                  result='unsupported Codex auth method: apikey')],
         novelty='UNESTABLISHED: no matching formula in inspected passages; no comprehensive effective-rank survey',
         uninspected_context_references=['EGNO Tensor Categories','Ostrik ranks 2 and 3',
             'Ostrik module-category classification','Bruillard et al. arXiv:1606.09270',
             'Bruillard-Ng-Rowell-Wang arXiv:1310.7050'],
         unresolved=['full exceptional Morita zoo','smallest genuinely open violating ring',
                     'current status of the LPW dimension-7224 ring']))


def validate():
    cards=(ROOT/'CARDS.md').read_text()
    headings=re.findall(r'^## (A4\d\d).* — (REFUTED|KNOWN|TRIVIAL|SURVIVES)$',cards,re.M)
    assert len(headings)==19,headings
    assert len(set(x for x,_ in headings))==19
    verdicts={v:sum(w==v for _,w in headings) for v in ['REFUTED','KNOWN','TRIVIAL','SURVIVES']}
    assert verdicts=={'REFUTED':12,'KNOWN':4,'TRIVIAL':2,'SURVIVES':1}
    broken=[]
    for link in re.findall(r'\]\(([^)]+)\)',cards):
        if not link.startswith('http') and not (ROOT/link).exists():
            broken.append(link)
    assert not broken,broken
    data_files=[]
    for p in sorted(OUT.glob('*.json')):
        if p.name in ['validation.json','manifest.json']:
            continue
        json.loads(p.read_text())
        data_files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,
                               sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    bounds=json.loads((OUT/'all_orders_through_60_bounds.json').read_text())
    assert len(bounds['electric_and_twisted_wall_bounds'])==261
    assert all(x['candidate_pass'] for x in bounds['electric_and_twisted_wall_bounds'])
    assert all(x['candidate_pass'] for x in bounds['untwisted_magnetic_wall_bounds'])
    tex=(ROOT/'FLAGSHIP.tex').read_text()
    # Static TeX checks. They do not substitute for a successful PDF build.
    envs=re.findall(r'\\(begin|end)\{([^}]+)\}',tex)
    stack=[]
    for action,name in envs:
        if action=='begin':stack.append(name)
        else:
            assert stack and stack.pop()==name,(action,name)
    assert not stack
    labels=set(re.findall(r'\\label\{([^}]+)\}',tex))
    refs=set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex))
    assert refs<=labels,refs-labels
    bib=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    cites={key for group in re.findall(r'\\cite\{([^}]+)\}',tex) for key in group.split(',')}
    assert cites<=bib,cites-bib
    save('validation.json',dict(cards=len(headings),verdicts=verdicts,broken_links=broken,
         parsed_json_files=len(data_files),order_divisor_pairs=261,
         literature_novelty='UNESTABLISHED',qualified_flagships=0,
         candidate_survivors=1,environment=sys.executable,
         latex_static_checks='balanced environments, resolved labels and citations',
         pdf_build='MiKTeX engine produced no output and was interrupted; no PDF claimed'))
    save('manifest.json',dict(files=data_files,scripts=[
        dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        for p in sorted((ROOT/'scripts').glob('*.py'))]))
    print(json.dumps(dict(cards=19,verdicts=verdicts,json_files=len(data_files))))


if __name__=='__main__':
    arithmetic()
    literature()
    validate()
