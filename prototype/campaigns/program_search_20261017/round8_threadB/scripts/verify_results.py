"""Read-only, independent formula checks of saved certificates and deliverables."""
import hashlib
import json
import math
import os
import re
from collections import Counter
from pathlib import Path

import sympy as sp

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"


def read(name):return json.loads((OUT/name).read_text())


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    saved=read("input_manifest.json")
    current={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted((ROOT/"inputs").rglob('*')) if p.is_file()}
    assert saved==current
    groups=read("group_corpus.json")
    checked=0
    for r in groups["groups"]:
        family=r["family"]; order=r["order"]; name=r["name"]
        if "class_sizes" in r:
            assert sum(r["class_sizes"])==order
            assert all(order%c==0 for c in r["class_sizes"])
            assert sum(r["element_order_histogram"].values())==order
        if family=="abelian": expected=order**2
        elif family=="dihedral":
            n=order//2;expected=(n*n+7)//2 if n%2 else n*n//2+14
        elif family=="dicyclic": expected=2*(order//4)**2+14
        elif family=="affine":
            q=int(re.search(r',(\d+)\)',name)[1]); expected=q*q-q+2
        elif family=="extraspecial":
            p,n=map(int,re.search(r'\((\d+),(\d+)\)',name).groups())
            expected=p*(p**(2*n)+p-1)+(p**(2*n)-1)*(p**(2*n-1)+p*p-p)
        else: continue
        assert r["double_rank"]==expected,(name,r["double_rank"],expected)
        checked+=1
    rows=read("output_count_bounds.json")["rows"]
    n=sp.symbols('n',integer=True)
    expression=n**3/sp.Integer(6)-5*n*n/sp.Integer(2)+4*n/sp.Integer(3)
    for row in rows:
        assert expression.subs(n,row["n"])==row["log_p_distinct_centers_lower_bound"]
    assert read("fractionalization_obstructions.json")["independent_bar_unobstructed_count"]==28
    cards=(ROOT/"CARDS.md").read_text()
    headings=re.findall(r'^## (B8\d\d) .*? — (.+)$',cards,re.M)
    assert [x[0] for x in headings]==[f'B8{i:02}' for i in range(1,18)]
    verdicts=Counter(v.split(';')[0] for _,v in headings)
    assert verdicts=={"REFUTED":11,"KNOWN":5,"UNRESOLVED":1}
    tex=(ROOT/"FLAGSHIP.tex").read_text()
    depth=0
    for index,char in enumerate(tex):
        if char not in '{}':continue
        backslashes=0;before=index-1
        while before>=0 and tex[before]=='\\':backslashes+=1;before-=1
        if backslashes%2:continue
        depth+=1 if char=='{' else -1
        assert depth>=0
    assert depth==0
    assert tex.count(r'\begin{')==tex.count(r'\end{')
    assert r'\begin{document}' in tex and r'\end{document}' in tex
    cites=set(re.findall(r'\\cite(?:\[[^\]]*\])?\{([^}]+)\}',tex))
    keys=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    assert set(','.join(cites).split(','))<=keys
    for env in ['proof','proposition','longtable','tabular','itemize','thebibliography']:
        assert tex.count(r'\begin{'+env+'}')==tex.count(r'\end{'+env+'}')
    compilation=read('tex_validation.json') if (OUT/'tex_validation.json').exists() else None
    result={"status":"passed","environment":os.environ["CONDA_DEFAULT_ENV"],
        "input_files_unchanged":len(current),"independent_group_rank_formulas":checked,
        "verdict_counts":dict(verdicts),"rings_checked":read("ring_audit.json")["checked"],
        "pdf_compiled":bool(compilation and compilation['compiled']),
        "limits":"Independent arithmetic/formula checks and TeX source checks; not proofs of cited categorical theorems."}
    (OUT/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))


if __name__=='__main__':main()
