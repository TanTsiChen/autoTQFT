"""Extra searches for the product criterion and rank specialization."""
from pathlib import Path
import measure, json, sys
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
queries=[
'all:"quantum satisfiability" AND (all:"generic" OR all:"product state" OR all:"geometrization" OR all:"matching" OR all:"Lovasz")',
'all:"quantum satisfiability" AND (all:"rank" OR all:"qudits" OR all:"lattice")',
'(all:"QSAT" OR all:"quantum satisfiability") AND (all:"product solutions" OR all:"product satisfiability" OR all:"dimer" OR all:"PRODSAT")',
'(all:"quantum satisfiability" OR all:"quantum Lovasz local lemma") AND (all:"honeycomb" OR all:"hexagonal" OR all:"Shearer" OR all:"hard-core")',
'(all:"frustration-free" OR all:"frustration free") AND (all:"generic" OR all:"random") AND (all:"qudits" OR all:"rank" OR all:"qutrits" OR all:"dimension")',
'all:"quantum satisfiability" AND (all:"algebraic geometry" OR all:"product states" OR all:"multihomogeneous")',
]
for i,q in enumerate(queries,37):
    dest=Path(f'refs/r9_lit_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dest.read_bytes())['rows'] if dest.exists() else lit.arxiv(q,100)
    if rows is None:
        print('failed',flush=True)
        continue
    dest.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
