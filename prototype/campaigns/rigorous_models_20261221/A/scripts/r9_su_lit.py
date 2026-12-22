"""Additional spin-one, singular-support and query references."""
from pathlib import Path
import measure, json, sys
measure.begin()
sys.path.insert(0,str(Path('../tools').resolve()))
import lit
queries=[
'(all:"AKLT" OR all:"valence bond solid") AND (all:"arbitrary graph" OR all:"general graph" OR all:"generalized" OR all:"arbitrary lattice")',
'(all:"spin-1" OR all:"spin-one") AND (all:"frustration-free" OR all:"frustration free") AND (all:"bilinear" OR all:"biquadratic" OR all:"exact ground states" OR all:"AKLT")',
'(all:"spin-1" OR all:"spin-one") AND (all:"frustration-free" OR all:"frustration free") AND (all:"topological order" OR all:"spin liquid" OR all:"two-body" OR all:"SU(2)")',
'(all:"frustration free" OR all:"frustration-free") AND (all:"classification" OR all:"no-go" OR all:"obstruction") AND (all:"Heisenberg" OR all:"AKLT" OR all:"spin-1")',
'(all:"spin-one" OR all:"spin-1") AND (all:"alternating" OR all:"inhomogeneous" OR all:"dimerized") AND (all:"bilinear-biquadratic" OR all:"biquadratic")',
'all:"valence bond" AND (all:"Korepin" OR au:Korepin OR all:"arbitrary graphs") AND (all:"uniqueness" OR all:"degeneracy" OR all:"graphs")',
'(all:"projector Hamiltonian" OR all:"projector Hamiltonians" OR all:"projection Hamiltonian") AND (all:"spin-one" OR all:"spin-1")',
'(all:"railroad" OR all:"switch" OR all:"pulse clock") AND (all:"Feynman" OR all:"Hamiltonian computer" OR all:"quantum clock") AND (all:"two-body" OR all:"two-local" OR all:"2-local" OR au:Nagaj)',
'(all:"quantum eraser" OR all:"quantum erasure" OR all:"measurement-based") AND (all:"history state" OR all:"circuit-to-Hamiltonian" OR all:"Feynman clock")',
'(all:"Feynman clock" OR all:"Hamiltonian computer" OR all:"Hamiltonian quantum computer") AND (all:"quantum walk" OR all:"universal") AND (all:"two-body" OR all:"2-local" OR au:Nagaj)',
'(all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"two-point" OR all:"marginal" OR all:"quantum codes") AND (all:"ground states" OR all:"frustration free" OR all:"quantum satisfiability")',
]
for i,q in enumerate(queries,26):
    dest=Path(f'refs/r9_lit_{i:02}.json')
    print(i,q,flush=True)
    rows=json.loads(dest.read_bytes())['rows'] if dest.exists() else lit.arxiv(q,100)
    if rows is None:
        print('failed',flush=True)
        continue
    dest.write_text(json.dumps(dict(method='arxiv',query=q,limit=100,rows=rows),indent=2)+'\n')
    lit.out(rows,False)
    sys.stdout.flush()
