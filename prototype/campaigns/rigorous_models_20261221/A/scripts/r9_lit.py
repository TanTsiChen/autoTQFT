"""Search with the shared query client. Retain exact query and abstract metadata."""
from pathlib import Path
import measure, json, sys
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
queries=[
'(all:"qutrit" OR all:"qutrits" OR all:"spin-1") AND (all:"two-local" OR all:"2-local" OR all:"two-body") AND (all:"frustration-free" OR all:"quantum satisfiability" OR all:"qutrit clock")',
'all:"quantum 2-SAT" OR all:"2-QSAT" OR all:"quantum 2-satisfiability" OR all:"qudit QSAT"',
'(all:"clock" OR all:"propagation" OR all:"history state") AND (all:"qutrit" OR all:"qutrits") AND (all:"frustration free" OR all:"frustration-free" OR all:"QMA")',
'(all:"Motzkin" OR all:"Fredkin") AND (all:"Hamiltonian" OR all:"spin chain")',
'(all:"quantum code" OR all:"topological order" OR all:"ground space") AND (all:"frustration free" OR all:"frustration-free") AND (all:"two-body" OR all:"two-local" OR all:"2-local")',
'(all:"qubits" OR all:"spin-1/2") AND (all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"string-net" OR all:"Levin-Wen" OR all:"quantum double")',
'(all:"string-net" OR all:"Levin-Wen") AND (all:"gadget" OR all:"two-body" OR all:"Hamiltonian simulation" OR all:"two-local" OR all:"nonperturbative")',
'(all:"Hamiltonian gadget" OR all:"Hamiltonian gadgets" OR all:"perturbative gadgets" OR all:"exact gadget") AND (all:"ground space" OR all:"two-body" OR all:"two-local" OR all:"simulation")',
'(all:"string-net" OR all:"string net" OR all:"Levin-Wen") AND (all:"quantum circuit" OR all:"quantum gates" OR all:"qubits")',
'(all:"Haagerup" OR all:"Fibonacci") AND (all:"microscopic" OR all:"two-body" OR all:"two-local" OR all:"qubits") AND (all:"anyon" OR all:"topological order" OR all:"string-net")',
'(all:"quantum Markov" OR all:"Markov states" OR all:"conditional entropy") AND (all:"frustration free" OR all:"frustration-free" OR all:"topological order" OR all:"separability")',
'(all:"quantum marginals" OR all:"local marginals" OR all:"reduced density") AND (all:"frustration free" OR all:"frustration-free") AND (all:"two-body" OR all:"two-local" OR all:"2-local")',
'(all:"qutrit" OR all:"spin-1") AND (all:"toric code" OR all:"quantum double" OR all:"string-net" OR all:"Levin-Wen") AND (all:"two-body" OR all:"frustration-free" OR all:"two-site")',
'(all:"Feynman clock" OR all:"circuit-to-Hamiltonian" OR all:"history-state") AND (all:"quantum satisfiability" OR all:"two-local" OR all:"2-local" OR all:"two-body" OR all:"two-dimensional clock")',
]
for i,q in enumerate(queries):
    dest=Path(f'refs/r9_lit_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dest.read_bytes())['rows'] if dest.exists() else lit.arxiv(q,100)
    if rows is None:
        print('failed',flush=True)
        continue
    dest.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
