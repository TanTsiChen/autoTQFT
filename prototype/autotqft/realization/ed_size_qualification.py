"""Complete matched-size ED campaigns and conditional extrapolation controls."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import time

import numpy as np

from autotqft.realization import ed_qualification, ed_size_controls, finite_size


def scaling_checks(records, *, families, seeds, sites, faults):
    reports, errors = [], []
    for family in families:
        for seed in seeds:
            for fault in faults:
                found = {r['sites']: r for r in records if r.get('family') == family and
                         r.get('seed') == seed and r.get('fault') == fault}
                qs = sorted({p['q'] for record in found.values()
                             for p in record.get('gap_report', {}).get('prefixes', [])})
                comparison = {'series': [{'q': q, 'points': [
                    {'shape': [size], 'gap_assessment': point}
                    for size in sites if size in found for point in found[size].get('gap_report', {}).get('prefixes', [])
                    if point['q'] == q]} for q in qs]}
                # These two families have a separate full-Fock analytic law
                # for q=1: m+2t(1-cos(pi/(L+1))). Its Taylor remainder is
                # bounded by 9t/(L+1)^4. No oracle input reaches the ED solver.
                if family not in {'fermion_critical', 'fermion_massive'}:
                    reports.append({'family': family, 'seed': seed, 'fault': fault,
                        'raw_series': comparison, 'scaling_status': 'no_asymptotic_model_declared'})
                    continue
                relevant = {'series': [row for row in comparison['series'] if row['q'] == 1]}
                parameter_rows = [record['parameters'] for record in found.values() if 'parameters' in record]
                if not parameter_rows:
                    reports.append({'family': family, 'seed': seed, 'fault': fault,
                                    'scaling_status': 'missing_physical_cases'})
                    continue
                mass = Fraction(parameter_rows[0]['mass'])
                hopping = Fraction(parameter_rows[0]['strong_hopping'])
                assert all(Fraction(p['mass']) == mass and Fraction(p['strong_hopping']) == hopping for p in parameter_rows)
                amplitude = {'rational': [(9*hopping).numerator, (9*hopping).denominator]}
                result = finite_size.assess(relevant,
                    coordinates=[{'shape': [size], 'length': size+1} for size in sites],
                    models=[{'id': 'quadratic_boundary_length', 'powers': [2],
                             'remainder_amplitude': amplitude, 'remainder_power': 4},
                            {'id': 'additional_inverse_length_correction', 'powers': [1, 2],
                             'remainder_amplitude': amplitude, 'remainder_power': 4}])
                for row in result['series']:
                    for fit in row['fits']:
                        if fit['limit_interval'] is not None:
                            lower, upper = [Fraction(*x['rational']) for x in fit['limit_interval']]
                            if not lower <= mass <= upper:
                                errors.append({'family': family, 'seed': seed, 'fault': fault,
                                    'kind': 'known_limit_excluded', 'model': fit['model'], 'drop_smallest': fit['drop_smallest']})
                    if fault == 'none' and row['status'] != ('zero_limit_compatible' if mass == 0 else 'positive_within_declared_checks'):
                        errors.append({'family': family, 'seed': seed, 'fault': fault,
                            'kind': 'useful_conditional_assessment_missing', 'status': row['status']})
                if fault == 'none' and not result['series']:
                    errors.append({'family': family, 'seed': seed, 'fault': fault, 'kind': 'missing_gap_series'})
                reports.append({'family': family, 'seed': seed, 'fault': fault, 'raw_series': comparison,
                                'assessment': result, 'known_limit_for_qualification_only': str(mass)})
    return {'status': 'failed' if errors else 'passed', 'errors': errors, 'series': reports}


def campaign(output, *, families, seeds, sites, faults):
    families, seeds, sites, faults = map(tuple, (families, seeds, sites, faults))
    if (not all((families, seeds, sites, faults)) or
            any(len(set(items)) != len(items) for items in [families, seeds, sites, faults]) or
            any(f not in ed_size_controls.FAMILIES for f in families) or
            any(type(s) is not int or s < 0 for s in seeds) or
            any(type(s) is not int or not 6 <= s <= 10 for s in sites) or
            any(f not in {'none', 'omit_lowest', 'biased_boundary'} for f in faults)):
        raise ValueError('Declare unique complete supported family/seed/site/fault ranges.')
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    planned = [(family, seed, size, fault) for family in families for seed in seeds for size in sites for fault in faults]
    plan = {'families': families, 'seeds': seeds, 'sites': sites, 'faults': faults, 'case_count': len(planned),
        'scope': 'complete matched-size qualification; fixed couplings, full tensor spaces and disjoint validation',
        'resume': 'none; retain every completed attempt',
        'oracle_boundary': 'ordinary solvers receive physical inputs and fixed allocation only; named negative controls inject deliberately faulty native frames'}
    (output/'plan.json').write_text(json.dumps(plan, indent=2)+'\n')
    records, rows, started = [], [], time.monotonic()
    for index, (family, seed, size, fault) in enumerate(planned):
        identity = f'{family}-l{size}-s{seed}-{fault}'
        print(json.dumps({'phase': 'size_qualification_start', 'case': identity,
                          'completed': index, 'total': len(planned)}), flush=True)
        before, case = time.monotonic(), None
        try:
            case = ed_size_controls.make_case(family, seed, size, fault=fault)
            def observer(event):
                if event.get('phase') in {'eigensolve_start', 'eigensolve_return', 'solver_fallback',
                    'solver_continuation', 'window_expand', 'eigensolve_quality_failure'}:
                    print(json.dumps({'case': identity, **event}), flush=True)
            record, summary = ed_qualification.run_case(case, observer=observer)
            (output/(identity+'.summary.json')).write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')
        except Exception as error:
            record = {'status': 'failed', 'errors': [{'kind': 'execution_or_assessment_failure',
                       'type': type(error).__name__, 'message': str(error)}]}
        record.update(id=identity, family=family, seed=seed, sites=size, fault=fault,
                      elapsed_seconds=time.monotonic()-before)
        if case is not None:
            record.update({key: case[key] for key in ['dimension', 'parameters', 'matrix_sha256', 'options',
                'required_counts', 'oracle_resolution', 'recovery_expectation', 'count_physical', 'precision_policy']})
            record['oracle_energies'] = case['oracle_values'].tolist()
            if record['status'] != 'passed':
                np.savez(output/(identity+'.oracle.npz'), matrix=case['matrix'],
                         energies=case['oracle_values'], states=case['oracle_states'])
                (output/(identity+'.physical.json')).write_text(json.dumps(case['document'], indent=2)+'\n')
        (output/(identity+'.json')).write_text(json.dumps(record, indent=2, allow_nan=False)+'\n')
        records.append(record)
        rows.append({key: record[key] for key in ['id', 'family', 'seed', 'sites', 'fault', 'status', 'errors', 'elapsed_seconds']})
        print(json.dumps({'phase': 'size_qualification_return', **rows[-1],
                          'completed': index+1, 'total': len(planned)}), flush=True)
    scaling = scaling_checks(records, families=families, seeds=seeds, sites=sites, faults=faults)
    (output/'scaling.json').write_text(json.dumps(scaling, indent=2, allow_nan=False)+'\n')
    failures = Counter(error['kind'] for row in rows for error in row['errors'])
    failures.update(error['kind'] for error in scaling['errors'])
    result = {'status': 'failed' if failures else 'passed', 'planned': len(planned), 'completed': len(rows),
        'failure_counts': dict(failures), 'cases': rows, 'elapsed_seconds': time.monotonic()-started,
        'scaling_status': scaling['status'], 'next_action': 'retain counterexamples; qualify repairs on unchanged cases before disjoint validation'}
    (output/'report.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = campaign(args.output, **json.loads(Path(args.plan).read_text()))
    print(json.dumps({key: result[key] for key in ['status', 'planned', 'completed', 'failure_counts']}), flush=True)
    raise SystemExit(0 if result['status'] == 'passed' else 1)


if __name__ == '__main__':
    main()
