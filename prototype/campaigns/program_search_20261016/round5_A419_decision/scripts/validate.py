"""Final artifact validation; mathematical checks are in the computation scripts."""
import ast
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import numpy as np
import sympy as sp
from common import ROOT,OUT,covers,LOGC,save

assert '<local-python-env>' in sys.executable
def read(name):return json.loads((OUT/name).read_text())

for path in (ROOT/'scripts').glob('*.py'):ast.parse(path.read_text())
json_files=list(OUT.rglob('*.json'))
for path in json_files:json.loads(path.read_text())
groups=read('group_catalogue.json')
assert len(groups['rows'])==3154
assert groups['maximum']['name']=='M22'
assert abs(groups['maximum']['log_ratio']-math.log(443520)/11)<1e-14
for g in groups['rows']:
    assert covers(g['classes']-1,g['order'])
    if 'class_sizes' in g:
        assert len(g['class_sizes'])==g['classes'] and sum(g['class_sizes'])==g['order']
for g in read('m22_modules.json')['rows']:
    assert g['classes']==sum(o['stabilizer_classes'] for o in g['orbits_on_dual'])
    assert sum(o['orbit'] for o in g['orbits_on_dual'])==1024
    for o in g['orbits_on_dual']:
        assert o['orbit']*o['stabilizer_order']==443520
        assert sum(o['class_sizes'])==o['stabilizer_order']
        assert len(o['class_sizes'])==o['stabilizer_classes']
assert sorted(g['classes'] for g in read('m22_modules.json')['rows'])==[43,47]

quantum=read('quantum.json')['rows'];assert len(quantum)==275
for q in quantum:
    if q['certificate']!='OSTRIK_RANK_AT_MOST_TWO':assert covers(q['rank']-1,Fraction(q['dimension_upper']))
    if 'neutral_subcategory' in q:
        n=q['neutral_subcategory']
        if n['rank']>2:assert covers(n['rank']-1,Fraction(n['dimension_upper']))
eh=read('exotica.json')
for x in eh['rows']:
    if x['name'].startswith('Extended'):
        assert covers(x['rank']-1,Fraction(x['dimension_interval'][1]))
rank3=[q for q in quantum if q['rank']==3]
rank3 += [q['neutral_subcategory'] for q in quantum if q.get('neutral_subcategory',{}).get('rank')==3]
for q in rank3:
    v=sp.Rational(q['dimension_upper'])
    assert (6+2*sp.sqrt(3)-v).is_positive
records=read('category_records.json')['maxima'];assert [x['rank'] for x in records]==list(range(1,11))
assert records[5]['name']=='Extended Haagerup EH1'
assert read('ring_independent.json')['schur_triples']==343
assert len(read('multiplicity_free_audit.json')['rows'])==115
assert read('old_genus_spectra_audit.json')['old_A13_failure_at_25']
s6=read('s6_double_fusion.json')
assert s6['maximum']==13 and s6['coefficient_count']==92**3
assert s6['maximum_witness_count']==1
tensor=np.load(OUT/'s6_double_fusion_tensor.npz')['fusion']
assert tensor.shape==(92,92,92) and int(tensor.max())==13
assert sum(s6['coefficient_histogram'].values())==92**3
assert all(int(np.count_nonzero(tensor==int(k)))==v for k,v in s6['coefficient_histogram'].items())

# The input manifest was supplied before this round. Check it against the
# read-only inputs, rather than merely producing a new after-the-fact hash.
manifest=json.loads((ROOT/'inputs/A_results/manifest.json').read_text())
checked=0
for row in manifest['files']:
    path=ROOT/'inputs/A_results'/Path(row['path']).name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'];checked+=1
for row in manifest['scripts']:
    path=ROOT/'inputs/A_scripts'/Path(row['path']).name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'];checked+=1

tex=(ROOT/'A419_DECISION.tex').read_text()
assert r'\input{' not in tex
stack=[]
for op,name in re.findall(r'\\(begin|end)\{([^}]+)\}',tex):
    if op=='begin':stack.append(name)
    else:assert stack.pop()==name
assert not stack
bib=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
citations={x for cs in re.findall(r'\\cite\{([^}]+)\}',tex) for x in cs.split(',')}
assert citations<=bib
assert re.search(r'\\textbf\{Verdict: SURVIVES',tex)
message=(ROOT/'final_message.txt').read_text();assert len(message)<3500,len(message)
save('validation.json',dict(status='PASS',python=sys.executable,sympy=sp.__version__,
    input_manifest_hashes_checked=checked,parsed_json_files=len(json_files),computed_or_formula_group_rows=3154,
    quantum_cases=275,affine_semilinear_cases=200,S6_double_fusion_coefficients=92**3,
    final_message_characters=len(message),
    latex='Standalone source; static validation of environments and citation keys; not compiled to PDF',
    remaining_gaps=['primary citations listed in literature_audit.json',
        'Landau maxima k=7..14','uncomputed sporadic cover and automorphism class numbers',
        'unrestricted integral/quadratic/Morita and condensation cases']))
files=[p for p in ROOT.rglob('*') if p.is_file() and not any(x in p.parts for x in ['inputs','__pycache__']) and p.name not in ['run.log','manifest.json']]
save('manifest.json',dict(files=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(files)]))
print('Validation passed; final message characters:',len(message),'input hashes:',checked)
