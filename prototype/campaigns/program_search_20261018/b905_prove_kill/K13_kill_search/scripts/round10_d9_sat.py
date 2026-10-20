"""Encode exact phase polynomials and save a resolution/RUP exclusion proof."""
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

from pysat.solvers import Glucose4

from algebra import echelon, reduce
from round10_d9_mixed import ROOT, peak_bytes


def encode(dimension, polynomials):
    clauses = []
    monomial = {i+1:i+1 for i in range(dimension)}
    next_variable = dimension
    used = 0
    for polynomial in polynomials:
        used |= polynomial
    for index, (i, j) in enumerate(combinations(range(dimension), 2), 1+dimension):
        if not (used >> index) & 1:
            continue
        next_variable += 1
        y, a, b = next_variable, i+1, j+1
        monomial[index] = y
        clauses += [[-y, a], [-y, b], [y, -a, -b]]
    for polynomial in polynomials:
        terms = [variable for index, variable in monomial.items() if polynomial >> index & 1]
        target = polynomial & 1
        if not terms:
            if target:
                clauses.append([])
            continue
        accumulator = terms[0]
        for term in terms[1:]:
            next_variable += 1
            y, a, b = next_variable, accumulator, term
            # y = a XOR b, with no solver-native parity constraints.
            clauses += [[a, b, -y], [-a, -b, -y], [a, -b, y], [-a, b, y]]
            accumulator = y
        clauses.append([accumulator if target else -accumulator])
    return next_variable, clauses


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--class-index', required=True, type=int)
    args = parser.parse_args()
    path = ROOT/'results'/f'round10_d9_anomaly_{args.class_index}_0.json'
    data = json.loads(path.read_text())
    assert data['all_cubic_coefficients_covered']
    selected, basis = [], []
    for index, row in enumerate(data['records']):
        p = int(row['polynomial'])
        if reduce(p, basis):
            selected.append(index)
            basis = echelon(basis+[p])
    polynomials = [int(data['records'][i]['polynomial']) for i in selected]
    variables, clauses = encode(data['phase_quotient_dimension'], polynomials)
    prefix = ROOT/'results'/f'round10_d9_sat_{args.class_index}_0'
    cnf = prefix.with_suffix('.cnf')
    cnf.write_text(f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
    started = time.monotonic()
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        sat = solver.solve()
        proof = solver.get_proof() if not sat else None
        model = solver.get_model() if sat else None
        statistics = solver.accum_stats()
    proof_path = prefix.with_suffix('.rup')
    if proof is not None:
        proof_path.write_text('\n'.join(proof)+'\n')
    result = dict(class_index=args.class_index, section_index=0,
                  status='UNSAT_PENDING_INDEPENDENT_REPLAY' if not sat else 'SAT_CANDIDATE_REQUIRES_ALL_INVOLUTIONS',
                  selected_polynomial_record_indices=selected, selected_polynomial_count=len(selected),
                  cnf_variables=variables, cnf_clauses=len(clauses), proof_lines=len(proof) if proof is not None else None,
                  phase_point=sum(1 << (i-1) for i in model if 0 < i <= data['phase_quotient_dimension']) if sat else None,
                  solver='Glucose4', statistics=statistics, elapsed_seconds=time.monotonic()-started,
                  maximum_resident_set_bytes=peak_bytes(),
                  source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in [path,cnf]+([proof_path] if proof is not None else [])})
    prefix.with_suffix('.json').write_text(json.dumps(result, indent=2)+'\n')
    print(args.class_index, result['status'], 'polynomials', len(selected), 'proof lines', result['proof_lines'], flush=True)
    assert peak_bytes() < 3*1024**3


if __name__ == '__main__':
    main()
