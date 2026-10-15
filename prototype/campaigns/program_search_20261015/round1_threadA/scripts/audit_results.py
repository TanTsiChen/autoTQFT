"""Consistency audit of serialized evidence, separate from constructors."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,re
import sympy as s
from exact import Cyclo,su2
from real_cyclo import OrderedReal
R=Path('results')
cats=json.loads((R/'categories.json').read_text());bycat={c['name']:c for c in cats}
ops=json.loads((R/'condensations.json').read_text())+json.loads((R/'stress_condensations.json').read_text())
certs=json.loads((R/'all_genus_certificates.json').read_text());bycert={c['example']:c for c in certs}
cards=json.loads((R/'cards.json').read_text());rings=json.loads((R/'ring_checks.json').read_text())
assert len(bycat)==len(cats)==199
assert len({o['name'] for o in ops})==len(ops)==len(certs)==146
assert set(bycert)=={o['name'] for o in ops}
assert all(c['all_genus'] for c in certs)
assert len(cards)==20 and Counter(c['verdict'] for c in cards)=={'REFUTED':13,'KNOWN':4,'SURVIVES':3}
assert len(rings)==115
for r in rings:
    source=Path(f'inputs/rings/rings_rank{r["rank"]}.json')
    assert sha256(source.read_bytes()).hexdigest()==r['source_sha256']

module_dimension_checks=0;genus_recomputations=0;explicit_missing=[]
for o in ops:
    p,l=o['parent_gsd'],o['local_gsd']
    assert p[0]==o['parent_rank'] and l[0]==o['local_rank']
    cross=[p[i+1]*l[i]-p[i]*l[i+1] for i in range(5)]
    assert all(x>=0 for x in cross)
    cert=bycert[o['name']]
    if 'prefix_cross_products' in cert:
        assert cert['prefix_cross_products']==cross[:cert['tail_exponent_T']]
    if o['module_rank'] is not None:
        assert o['module_rank']==o['local_rank']+o['confined_rank']
    if o['name'].startswith(('product_','diagonal_')):continue
    pc=bycat.get(o['parent']);cc=bycat.get(o['child'])
    F=Cyclo(o.get('cyclotomic_order') or (pc or {}).get('cyclotomic_order') or 4)
    def squares(vs):return [F.parse(str(s.simplify(s.sympify(v)**2))) for v in vs]
    ps=([F.parse(v) for v in o['parent_dimension_squares']] if 'parent_dimension_squares' in o else squares(pc['dimensions']))
    if 'local_dimension_squares' in o:ls=[F.parse(v) for v in o['local_dimension_squares']]
    elif 'local_dimensions' in o:ls=squares(o['local_dimensions'])
    elif cc:ls=squares(cc['dimensions'])
    else:ls=[F.K.one]
    D=sum(ps,F.K.zero);E=sum(ls,F.K.zero);a=F.parse(o['algebra_dimension'])
    assert E*a*a==D
    for sq,z in [(ps,p),(ls,l)]:
        total=sum(sq,F.K.zero)
        recalc=[F.integer(total**(g-1)*sum((v**(1-g) for v in sq),F.K.zero)) for g in range(1,7)]
        assert recalc==z,(o['name'],recalc,z)
        genus_recomputations+=1
    if o.get('confined_dimensions') is not None:
        cs=squares(o['confined_dimensions'])
        assert len(cs)==o['confined_rank']
        assert len(ls)==o['local_rank']
        assert (sum(cs,F.K.zero)+E)*a==D
        module_dimension_checks+=1
    else:explicit_missing.append(o['name'])

# Algebraic embedding and nonunitary-dimension distinction are independently checked.
F,ds,ts,D,z=su2(3);O=OrderedReal(F);phi=ds[2]
assert phi*phi-phi==F.K.one
assert O.sign(phi)>0 and O.sign(F.galois(phi,3))<0
F,ds,ts,D,z=su2(10);O=OrderedReal(F);a=F.K.one+ds[6]
assert a*a-6*a+6==F.K.zero and O.sign(a-3)>0

names={r['example'] for r in next(c for c in cards if c['id']=='A19')['tests']}
assert names=={c['name'] for c in cats if c.get('weakly_integral') and 'modular' in c['kind']}
tex=Path('FLAGSHIP.tex').read_text()
assert 'Working document' not in tex
for path in re.findall(r'\\input\{([^}]+)\}',tex):assert Path(path).is_file()
envs=re.findall(r'\\(begin|end)\{([^}]+)\}',tex);stack=[]
for kind,name in envs:
    if kind=='begin':stack.append(name)
    else:assert stack.pop()==name
assert not stack
audit=dict(status='PASS',category_records=len(cats),operation_records=len(ops),ring_records=len(rings),
    verdict_counts=dict(Counter(c['verdict'] for c in cards)),test_rows=sum(len(c['tests']) for c in cards),
    all_genus_certificates=len(certs),max_finite_prefix=max(c.get('tail_exponent_T',0) for c in certs),
    serialized_genus_recomputations=genus_recomputations,module_dimension_recomputations=module_dimension_checks,
    operations_without_full_confined_dimensions=explicit_missing,
    input_ring_hashes_unchanged=True,tex_structure_and_input_paths_checked=True,
    pdf_status='Optional installed MiKTeX process stalled without output; terminated. No compiled PDF claimed.',
    limitations=['Arithmetic/corpus consistency, not universal theorem verification',
                 'Known category existence is cited, not independently reconstructed',
                 'No novelty-certified flagship obtained'])
(R/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps({k:v for k,v in audit.items() if k not in ['operations_without_full_confined_dimensions','limitations']},indent=2))
