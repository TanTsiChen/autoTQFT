"""Targeted dimension searches through the common lit.py, cache responses."""
from pathlib import Path
import measure, json, sys
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
queries=[
'all:"quantum 2-SAT" OR all:"quantum 2-SATisfiability" OR all:"2-QSAT"',
'(all:"qutrit" OR all:"qutrits" OR all:"qudits") AND (all:"quantum satisfiability" OR all:"quantum SAT" OR all:"frustration-free")',
'(all:"topological order" OR all:"toric code" OR all:"string-net") AND (all:"two-body" OR all:"two-local" OR all:"2-local")',
'(all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"frustration-free" OR all:"frustration free")',
'(all:"gadget" OR all:"gadgets") AND (all:"topological order" OR all:"quantum double" OR all:"toric code" OR all:"string-net")',
'(all:"qutrit" OR all:"qudit") AND (all:"gadget" OR all:"gadgets" OR all:"history state" OR all:"clock Hamiltonian")',
'(all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"history state" OR all:"clock Hamiltonian" OR all:"Feynman clock")',
'all:"frustration-free" AND (all:"Motzkin" OR all:"Fredkin" OR au:Gosset OR au:Laumann)',
'all:"Fibonacci" AND (all:"two-body" OR all:"two-local" OR all:"2-local" OR all:"qutrit" OR all:"spin-1" OR all:"string-net")',
'all:"frustration-free" AND (all:"topological order" OR all:"quantum error" OR all:"topologically ordered")',
'(all:"qubit" OR all:"spin-1/2") AND (all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"toric code" OR all:"exact ground" OR all:"topological")',
'(all:"nonperturbative" OR all:"non-perturbative" OR all:"exact") AND (all:"two-local" OR all:"two-body" OR all:"2-local") AND (all:"gadgets" OR all:"gadget")',
'au:Haselgrove AND au:Osborne',
'all:"quantum satisfiability" OR all:"quantum k-SAT"',
'all:"qutrit" AND (all:"toric code" OR all:"string-net" OR all:"topological order" OR all:"quantum double")',
'(all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"quantum error correcting" OR all:"subsystem code" OR all:"degenerate ground")',
]
for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(len(queries))):
    q=queries[i]
    dest=Path(f'refs/r8_lit_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dest.read_bytes())['rows'] if dest.exists() else lit.arxiv(q,100)
    if rows is None:
        print('failed',flush=True)
        continue
    dest.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
