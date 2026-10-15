"""Static TeX artifact checks; not a substitute for a TeX engine compilation."""
from pathlib import Path
import re,json
p=Path('A13_DECISION.tex');text=p.read_text()
files=[p]+[Path(x+'.tex' if not x.endswith('.tex') else x) for x in re.findall(r'\\input\{([^}]+)\}',text)]
for f in files:
    assert f.exists(),f
    body=re.sub(r'(?<!\\)%[^\n]*','',f.read_text())
    stack=[]
    for kind,name in re.findall(r'\\(begin|end)\{([^}]+)\}',body):
        if kind=='begin':stack.append(name)
        else:assert stack and stack.pop()==name,(f,name)
    assert not stack,(f,stack)
    level=0
    for match in re.finditer(r'(?<!\\)[{}]',body):
        level+=1 if match.group()=='{' else -1
        assert level>=0,(f,match.start())
    assert level==0,(f,level)
labels=set(re.findall(r'\\label\{([^}]+)\}',text))
refs=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',text)
assert set(refs)<=labels
bib=set(re.findall(r'\\bibitem\{([^}]+)\}',text))
cites={c for group in re.findall(r'\\cite\{([^}]+)\}',text) for c in group.split(',')}
assert cites<=bib
assert len(Path('final_message.md').read_text())<3500
for name,count in [('exceptional',21),('group_centres',37),('diagonals',64),('galois_controls',30)]:
    rows=json.loads(Path('results',name+'.json').read_text())
    assert len(rows)==count and all(r['certificate']['status']=='PASS' for r in rows)
pairs=json.loads(Path('results/group_pairs.json').read_text())
assert len(pairs)==329
rows={r['name']:r for r in json.loads(Path('results/group_centres.json').read_text())}
assert all(p['certificate_row'] in rows and rows[p['certificate_row']]['quotient_order']==p['quotient_order'] for p in pairs)
report=dict(status='STATIC_CHECK_PASS',tex_files=[str(f) for f in files],references_resolve=True,
            group_pair_references=329,unitary_certificates=122,galois_controls=30,
            PDF_compilation='UNVERIFIED: local MiKTeX pdflatex produced no output during compilation; even --version timed out after 10 seconds. No PDF claimed.')
Path('results/document_check.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
