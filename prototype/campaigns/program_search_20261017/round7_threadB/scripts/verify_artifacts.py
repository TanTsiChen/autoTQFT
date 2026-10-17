#!/usr/bin/env python
"""Verify artifact bindings and read-only inputs; statically check the TeX."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
cards=json.loads((RESULTS/'cards.json').read_text())
assert len(cards)==17 and all(c['verdict']=='REFUTED' for c in cards)
assert {c['id'] for c in cards}=={f'B{i}' for i in range(701,718)}
for card in cards:
    witness=json.loads((RESULTS/card['evidence_file']).read_text())[card['evidence_key']]
    assert witness==card['witness']
manifest=json.loads((RESULTS/'input_manifest.json').read_text())
assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
           for name,sha in manifest.items())
math_status=json.loads((RESULTS/'validation.json').read_text())
assert math_status['status']=='PASS' and math_status['input_manifest_unchanged']
algebraic=json.loads((RESULTS/'algebraic_witnesses.json').read_text())
assert algebraic['B708']['cocycle_equation_checks']==625
assert len(algebraic['B709']['fixed_theory_Seifert_family']['matrix_checks'])==7
tex=(ROOT/'FLAGSHIP.tex').read_text()
stack=[]
for m in re.finditer(r'\\(begin|end)\{([^}]+)\}',tex):
    if m[1]=='begin':stack.append(m[2])
    else:assert stack and stack.pop()==m[2],m[0]
assert not stack
labels=set(re.findall(r'\\label\{([^}]+)\}',tex))
assert set(re.findall(r'\\eqref\{([^}]+)\}',tex))<=labels
bib=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
assert {x for part in re.findall(r'\\cite\{([^}]+)\}',tex) for x in part.split(',')}<=bib
balance=0
for m in re.finditer(r'(?<!\\)[{}]',re.sub(r'(?<!\\)%[^\n]*','',tex)):
    balance+=1 if m[0]=='{' else -1
    assert balance>=0
assert balance==0
report={
    'status':'PASS','environment':'instrMCPdev','cards':len(cards),
    'verdicts':dict(Counter(c['verdict'] for c in cards)),
    'input_files_unchanged':len(manifest),
    'group_records':len(json.loads((RESULTS/'groups.json').read_text())),
    'cocycle_equations':625,'fixed_theory_Seifert_matrix_checks':7,
    'tex_static_checks':['balanced braces','matched environments','equation references','bibliography keys'],
    'pdf_compilation':'not completed: local MiKTeX stalled without output and was interrupted',
}
(RESULTS/'artifact_validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
