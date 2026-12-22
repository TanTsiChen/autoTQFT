from pathlib import Path
import sys,json,measure
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
for i,q in enumerate([
'au:Korepin AND all:"Fredkin"',
'au:Laumann AND (all:"quantum satisfiability" OR all:"QSAT")',
'all:"two-body" AND (all:"nonperturbative" OR all:"non-perturbative" OR all:"nonperturbatively") AND (all:"Hamiltonian" AND all:"qubits")',
'(all:"exact" OR all:"nonperturbative") AND (all:"two-body" OR all:"2-local" OR all:"two-local") AND (all:"Hamiltonian simulation" OR all:"circuit Hamiltonian" OR all:"clock")',
'(all:"exact" OR all:"nonperturbative") AND (all:"gadget" OR all:"gadgets") AND (all:"Hamiltonian simulation" OR all:"subdivision" OR all:"local Hamiltonian")',
'all:"quantum walk" AND (all:"perfect state transfer" OR all:"universal computation") AND (all:"interference" OR all:"switch")',
'all:"string-net" AND (all:"two-spin" OR all:"spin-1/2" OR all:"two-body" OR all:"gadget" OR all:"qubit")',
'(all:"topological codes" OR all:"toric code") AND (all:"two-spin" OR all:"two-qubit interactions" OR all:"gadget" OR all:"subsystem code")',
'(all:"local Hamiltonian" OR all:"two-body") AND (all:"two-particle reduced" OR all:"two-body marginals" OR all:"reduced density matrices")',
'all:"frustration-free" AND (all:"3-state" OR all:"2-QSAT" OR all:"spin-1" OR all:"qudit")',
'all:"subsystem codes" AND (all:"gapped" OR all:"energy gap" OR all:"Hamiltonian")',
'(all:"quantum 2-SAT" OR all:"2-QSAT" OR all:"2-local Hamiltonian") AND (all:"qutrit" OR all:"qudit" OR all:"low dimensional" OR all:"QMA1")']):
    dst=Path(f'refs/r8_more_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dst.read_bytes())['rows'] if dst.exists() else lit.arxiv(q,100)
    if rows is None:print('failed',flush=True);continue
    dst.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
