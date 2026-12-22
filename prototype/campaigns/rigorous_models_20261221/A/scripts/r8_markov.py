from pathlib import Path
import sys,json,measure
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
for i,q in enumerate([
'all:"weak monotonicity" AND (all:"entropy" OR all:"marginal")',
'all:"conditional entropy" AND (all:"frustration-free" OR all:"two-body" OR all:"ground states" OR all:"topological order")',
'all:"quantum Markov" AND (all:"topological order" OR all:"commuting Hamiltonians" OR all:"ground states")',
'all:"strong subadditivity" AND (all:"equality" OR all:"saturating")',
'(all:"two-body" OR all:"2-local" OR all:"two-local") AND (all:"low rank" OR all:"marginals") AND (all:"ground states" OR all:"frustration-free")',
'all:"quantum marginal" AND (all:"entropy inequalities" OR all:"graph" OR all:"frustration")',
'all:"nonperturbative" AND (all:"Hamiltonian gadget" OR all:"qubit gadgets" OR all:"mediator qubits" OR all:"two-local Hamiltonian")',
'all:"Fibonacci" AND (all:"spin-1/2" OR all:"qubits" OR all:"two-body") AND (all:"exact" OR all:"Hamiltonian")']):
    dst=Path(f'refs/r8_markov_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dst.read_bytes())['rows'] if dst.exists() else lit.arxiv(q,100)
    if rows is None:print('failed',flush=True);continue
    dst.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
