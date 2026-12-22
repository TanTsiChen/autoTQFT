"""Compare termwise FF pulse obstruction and the local qutrit gate with prior work."""
import sys,json,measure
from pathlib import Path
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
queries=[
'(all:"single excitation" OR all:"one excitation" OR all:"single particle" OR all:"one particle") AND (all:"frustration-free" OR all:"frustration free") AND (all:"two-body" OR all:"2-local" OR all:"two-local" OR all:"quantum code")',
'(all:"pulse clock" OR all:"pulse clocks" OR all:"one-hot clock" OR all:"unary clock") AND (all:"quantum" OR all:"Hamiltonian")',
'(all:"W state" OR all:"W states" OR all:"single excitation") AND (all:"parent Hamiltonian" OR all:"frustration-free" OR all:"two-body marginals")',
'(all:"constant excitation" OR all:"constant weight" OR all:"one-hot" OR all:"single excitation") AND (all:"quantum codes" OR all:"quantum error correction")',
'(all:"clock" OR all:"controlled gate" OR all:"controlled phase") AND (all:"2-QSAT" OR all:"quantum satisfiability" OR all:"two-local frustration-free" OR all:"qutrit gadgets")',
]
for i,q in enumerate(queries):
    path=Path(f'refs/r8_pulse_{i:02}.json')
    rows=json.loads(path.read_bytes())['rows'] if path.exists() else lit.arxiv(q,100)
    if rows is None:
        print('failed',i,q,flush=True)
        continue
    path.write_text(json.dumps(dict(query=q,rows=rows,limit=100),indent=2)+'\n')
    print(i,len(rows),q,flush=True)
    for v in rows:print(v['id'],' '.join(v['title'].split()),flush=True)
