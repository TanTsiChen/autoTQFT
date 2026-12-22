"""Matrix spaces, clocks and qubit compilation."""
from pathlib import Path
import measure, json, sys
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
queries=[
'(all:"bounded rank" OR all:"singular matrices") AND (all:"matrix space" OR all:"linear spaces" OR all:"spaces of matrices")',
'(all:"primitive" OR all:"compression") AND (all:"bounded rank" OR all:"rank at most two" OR all:"upper rank")',
'(all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"quantum marginal" OR all:"reduced spaces" OR all:"ground space")',
'(all:"operator pushing" OR all:"cleaning lemma" OR all:"transversal") AND (all:"local indistinguishability" OR all:"frustration free" OR all:"quantum code")',
'(all:"matrix spaces" OR all:"tensor ranks" OR all:"Schmidt ranks") AND (all:"frustration-free" OR all:"quantum satisfiability" OR all:"marginals")',
'(all:"qudit" OR all:"qutrit") AND (all:"quantum satisfiability" OR all:"2-QSAT" OR all:"quantum 2-SAT")',
'all:"Hamiltonian simulation" AND (all:"exact" OR all:"non-perturbative" OR all:"nonperturbative") AND (all:"two-local" OR all:"two-body" OR all:"2-local")',
'(all:"topological order" OR all:"toric code" OR all:"string-net") AND (all:"two-body" OR all:"two-local" OR all:"2-local" OR all:"spin-1/2") AND (all:"exact" OR all:"solvable")',
'(all:"Levin-Wen" OR all:"string-net") AND (all:"Haagerup" OR all:"fusion multiplicities" OR all:"fusion category" OR all:"fusion categories")',
'all:"non-perturbative" AND (all:"topological" OR all:"frustration-free" OR all:"Hamiltonian") AND all:"gadget"',
'(all:"Fibonacci" OR all:"non-Abelian") AND (all:"circuit" OR all:"simulation") AND (all:"string-net" OR all:"Turaev-Viro")',
'(all:"quantum SAT" OR all:"quantum satisfiability") AND (all:"qutrits" OR all:"qudits" OR all:"qutrit")',
]
for i,q in enumerate(queries,14):
    dest=Path(f'refs/r9_lit_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dest.read_bytes())['rows'] if dest.exists() else lit.arxiv(q,100)
    if rows is None:
        print('failed',flush=True)
        continue
    dest.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
