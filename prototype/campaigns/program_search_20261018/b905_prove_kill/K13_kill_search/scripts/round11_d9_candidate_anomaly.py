"""Cubic anomaly for filtration candidate zero, after the full mixed solve.

SAT is checked incrementally on independent necessary phase equations.
An UNSAT prefix is sufficient; a SAT prefix is never an exclusion or witness.
"""
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

from pysat.solvers import Glucose4

from algebra import echelon, pack, reduce
from round10_d9_full_anomaly import PolynomialEngine
from round10_d9_mixed import ROOT, peak_bytes
from round10_d9_sat import encode


def combine(word,basis):
    value=0
    for i,v in enumerate(basis):
        if word>>i&1:value^=v
    return value


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    parser=argparse.ArgumentParser()
    parser.add_argument('--family',choices=['filtration','rank20','rank19','parent37','parent58_phases'],default='filtration')
    parser.add_argument('--index',type=int,default=0)
    args=parser.parse_args()
    round_number=12 if args.family in ('rank19','parent37','parent58_phases') else 11
    source=f'results/round{round_number}_d9_{args.family}.json'
    key='codimension_five_candidates' if args.family=='filtration' else 'orbits'
    candidate=json.loads((ROOT/source).read_text())[key][args.index]
    lift=candidate['lift'];mixed=candidate['mixed_solution']
    assert mixed['consistent'] and not candidate['projected_polar_obstructions']
    previous=list(map(int,candidate['effective_phase_basis']))
    reduced=dict(lift)
    reduced['particular']=str(int(lift['particular'])^combine(mixed['particular'],previous))
    quotient=[combine(v,previous) for v in mixed['kernel']]
    reduced['homogeneous_basis']=candidate['discarded_phase_basis']+[str(v) for v in quotient]
    reduced['phase_space_constraint']='elementary lifts with zero mixed anomaly on the full fixed torus'
    engine=PolynomialEngine();records=[];selected=[];basis=[];proof=None;model=None
    started=time.monotonic();expected=sum(1 for d in (1,2,3) for _ in combinations(range(lift['lattice_image_rank']),d))
    for word,s,phases in engine.words(reduced,quotient):
        polynomial,_=engine.polynomial(s,phases)
        records.append(dict(image_word=word,polynomial=str(polynomial)))
        if reduce(polynomial,basis):
            selected.append(len(records)-1);basis=echelon(basis+[polynomial])
        if len(records)%40 and len(records)!=expected:continue
        polynomials=[int(records[i]['polynomial']) for i in selected]
        variables,clauses=encode(len(quotient),polynomials)
        with Glucose4(bootstrap_with=clauses,with_proof=True) as solver:
            satisfiable=solver.solve()
            proof=None if satisfiable else solver.get_proof()
            model=solver.get_model() if satisfiable else None
        # Glucose can detect an input/unit contradiction during construction
        # and return no proof lines. Explicitly request the final RUP clause;
        # the independent checker must still establish its unit contradiction.
        if proof is not None and (not proof or proof[-1].strip()!='0'):
            proof.append('0')
        print('candidate',args.family,args.index,'words',len(records),'independent',len(selected),'SAT',satisfiable,
              'seconds',round(time.monotonic()-started,1),flush=True)
        if not satisfiable:break
    prefix=ROOT/'results'/('round11_d9_candidate_anomaly' if args.family=='filtration' and args.index==0
                           else f'round{round_number}_d9_{args.family}_anomaly_{args.index}')
    cnf=prefix.with_suffix('.cnf')
    cnf.write_text(f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
    paths=[cnf,ROOT/source,ROOT/'results/round6_bw40_d9.json']
    if proof is not None:
        proof_path=prefix.with_suffix('.rup');proof_path.write_text('\n'.join(proof)+'\n');paths.append(proof_path)
    result=dict(status='UNSAT_PENDING_INDEPENDENT_REPLAY' if proof is not None else 'SAT_CANDIDATE_REQUIRES_ALL_INVOLUTIONS',
                candidate_index=args.index,restricted_lift=reduced,
                phase_quotient_basis=[str(x) for x in quotient],phase_quotient_dimension=len(quotient),
                records=records,selected_polynomial_record_indices=selected,
                image_words_evaluated=len(records),all_cubic_coefficients_covered=len(records)==expected,
                proof_lines=len(proof) if proof is not None else None,
                cnf_variables=variables,cnf_clauses=len(clauses),
                phase_point=sum(1<<(i-1) for i in model if 0<i<=len(quotient)) if model else None,
                maximum_resident_set_bytes=peak_bytes(),elapsed_seconds=time.monotonic()-started,
                source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    prefix.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    assert peak_bytes()<3*1024**3
    print(result['status'],flush=True)


if __name__=='__main__':main()
