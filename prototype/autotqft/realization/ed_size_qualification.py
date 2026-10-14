"""Complete matched-size ED campaigns and conditional extrapolation controls."""

from autotqft.realization import legacy_study_test_support
import argparse
from collections import Counter
from fractions import Fraction
from functools import partial
import json
from pathlib import Path
import time

import numpy as np

from autotqft.realization import ed_qualification, ed_size_controls, finite_size


def _observe_case(identity, event):
    if event.get('phase') in {'eigensolve_start', 'eigensolve_return', 'eigensolve_failure',
                             'solver_fallback', 'window_expand', 'native_solver_progress'}:
        print(json.dumps({'case': identity, **event}), flush=True)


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
            record, summary = ed_qualification.run_case_isolated(case, observer=partial(_observe_case, identity))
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


def geometry_campaign(output, *, families, seeds, instances, faults=('none',), max_dimension=2048):
    """Extend the existing qualification loop with complete physical rectangles.

    Every declared case is attempted. A failed case is retained and does not
    erase later independent cases. Oracle state/count information reaches only
    the assessor and explicitly injected negative controls.
    """
    families, seeds, instances, faults = map(tuple, (families, seeds, instances, faults))
    if (not all((families, seeds, instances, faults)) or len(set(families)) != len(families)
            or len(set(seeds)) != len(seeds) or len(set(faults)) != len(faults)
            or any(f not in ed_size_controls.RECTANGULAR_FAMILIES for f in families)
            or any(type(seed) is not int or seed < 0 for seed in seeds)
            or any(f not in ('none', 'omit_lowest', 'biased_boundary') for f in faults)):
        raise ValueError('Declare nonempty unique supported cases.')
    identities = set()
    for instance in instances:
        ed_size_controls.rectangular_model(families[0], instance['shape'], instance['periodic'])
        identity = (tuple(instance['shape']), tuple(instance['periodic']))
        if identity in identities:
            raise ValueError('Repeated geometry in qualification input.')
        identities.add(identity)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    plan = {'families': families, 'seeds': seeds, 'instances': instances, 'faults': faults,
            'max_dimension': max_dimension,
            'oracle_boundary': 'complete independent reference; ordinary solvers receive physical inputs and shared options only'}
    (output/'plan.json').write_text(json.dumps(plan, indent=2)+'\n')
    total = len(families)*len(seeds)*len(instances)*len(faults)
    rows, started = [], time.monotonic()
    for family in families:
        for seed in seeds:
            for instance in instances:
                for fault in faults:
                    identity = f"{family}-{instance['shape'][0]}x{instance['shape'][1]}-{int(instance['periodic'][0])}{int(instance['periodic'][1])}-s{seed}-{fault}"
                    print(json.dumps({'phase': 'geometry_case_start', 'case': identity,
                                      'completed': len(rows), 'total': total}), flush=True)
                    before, case = time.monotonic(), None
                    try:
                        case = ed_size_controls.rectangular_case(family, **instance, seed=seed, fault=fault,
                                                                 max_dimension=max_dimension)
                        record, summary = ed_qualification.run_case_isolated(case, observer=partial(_observe_case, identity))
                        (output/(identity+'.summary.json')).write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')
                    except Exception as error:
                        record = {'status': 'failed', 'errors': [{'kind': 'execution_or_assessment_failure',
                                  'type': type(error).__name__, 'message': str(error)}]}
                    record.update(id=identity, family=family, seed=seed, fault=fault, **instance,
                                  elapsed_seconds=time.monotonic()-before)
                    if case is not None:
                        record.update({k: case[k] for k in ('dimension', 'options', 'matrix_sha256', 'required_counts',
                                      'reference_ground_count', 'oracle_resolution', 'recovery_expectation')})
                        (output/(identity+'.physical.json')).write_text(json.dumps(case['document'], indent=2)+'\n')
                        if record['status'] != 'passed':
                            np.savez(output/(identity+'.oracle.npz'), matrix=case['matrix'],
                                     energies=case['oracle_values'], states=case['oracle_states'])
                    (output/(identity+'.json')).write_text(json.dumps(record, indent=2, allow_nan=False)+'\n')
                    row = {k: record[k] for k in ('id', 'status', 'errors', 'elapsed_seconds')}
                    rows.append(row)
                    print(json.dumps({'phase': 'geometry_case_return', **row, 'completed': len(rows), 'total': total}), flush=True)
    failures = Counter(error['kind'] for row in rows for error in row['errors'])
    report = {'status': 'failed' if failures else 'passed', 'planned': total, 'completed': len(rows),
              'failure_counts': dict(failures), 'cases': rows, 'elapsed_seconds': time.monotonic()-started,
              'scope': 'finite complete-reference qualification; no universal missed-state probability or phase verdict'}
    (output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def geometry_studies(output, *, studies, policy, observation_counts=(1, 2, 3, 4, 8, 16)):
    """Actual shared-instance studies with independent post-solve checks.

    This is a qualification loop over existing public tools, not a production
    scheduler or a physical phase classifier. No oracle is available during
    planning, solving, measurements or the public size comparison.
    """
    from types import SimpleNamespace
    from autotqft.realization.legacy_study_test_support import Worker
    from autotqft.realization import numerical_program
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/'plan.json').write_text(json.dumps({'studies': studies, 'policy': policy,
        'observation_counts': observation_counts}, indent=2)+'\n')
    rows, started = [], time.monotonic()
    for ordinal, study in enumerate(studies):
        family, instances, seed = study['family'], study['instances'], study.get('seed', 0)
        root = output/f's{ordinal+1:03d}'
        root.mkdir()
        model = ed_size_controls.rectangular_model(family, **instances[0], seed=seed)
        source = root/'model.json'
        source.write_bytes(numerical_program.encoded(model))
        legacy_study_test_support.prepare_task(source, root/'task', policy)
        worker = Worker(root/'run', 'numerical-study', numerical_task=root/'task')
        def call(name, **args):
            value = worker.dispatch('numerical-study.'+name, args)
            worker.checkpoint()
            return value
        experiments = call('create_experiment', instances=instances,
                           reason='Shared physical geometry study with unchanged couplings.')['experiments']
        results = []
        for experiment in experiments:
            print(json.dumps({'phase': 'geometry_study_start', 'study': ordinal+1,
                              'family': family, 'instance': experiment['instance'],
                              'experiment_id': experiment['experiment_id']}), flush=True)
            before = time.monotonic()
            result = call('run', experiment_id=experiment['experiment_id'])
            result['elapsed_seconds'] = time.monotonic()-before
            results.append((experiment, result))
            if result['status'] == 'computed':
                session = worker.numerical_session
                prefix = json.loads(session.resources[result['prefixes']['resource']])
                qs = [q for q in observation_counts if q <= len(prefix['prefixes'])]
                if qs:
                    lx, ly = experiment['instance']['shape']
                    center = (lx//2)*ly+ly//2
                    interior_neighbor = ((lx//2+1) % lx)*ly+ly//2
                    pairs = sorted({tuple(sorted(pair)) for pair in ((0, ly), (0, center), (center, interior_neighbor))})
                    call('measure', experiment_id=experiment['experiment_id'], kind='local', qs=qs, factor_indices=[0, center],
                         pairs=[list(pair) for pair in pairs], memory_bytes=policy['memory_bytes'],
                         reason='Compare boundary/interior local projections and correlations across candidate prefixes.')
                    call('measure', experiment_id=experiment['experiment_id'], kind='entanglement', qs=qs, regions=[list(range(ly))],
                         memory_bytes=policy['memory_bytes'], reason='Retain a declared physical column cut across geometries.')
            print(json.dumps({'phase': 'geometry_study_return', 'study': ordinal+1,
                              'experiment_id': experiment['experiment_id'],
                              'status': result['status'], 'elapsed_seconds': result['elapsed_seconds']}), flush=True)
        comparison = call('compare_sizes', experiment_ids=[p['experiment_id'] for p in experiments],
                          reason='Compare low-energy splitting and exterior gaps in separate boundary families.')
        fits = []
        for request in study.get('fits', []):
            selected = [p['experiment_id'] for p in experiments if p['instance']['periodic'] == request['periodic']
                        and p['instance']['shape'] in [point['shape'] for point in request['assumptions']['coordinates']]]
            fits.append(call('compare_sizes', experiment_ids=selected, qs=request['qs'], finite_size=request['assumptions'],
                             reason='Explicit conditional model for one geometry family and spectral quantity.'))
        call('analyze', observations='Finite spectra, observations and separate geometry families retained.',
             limitations='Conditional finite-size evidence; no automatic bulk gap or physical GSD.',
             next_questions='Inspect width, parity, boundary sensitivity and competing low manifolds.')
        # Independent references are constructed only after the study freezes.
        checks = []
        for experiment, result in results:
            check = {'plan': experiment['experiment_id'], 'instance': experiment['instance'], 'errors': [],
                     'elapsed_seconds': result['elapsed_seconds'], 'status': result['status']}
            if result['status'] != 'computed':
                check['errors'].append({'kind': 'declared_physical_study_not_computed'})
                checks.append(check)
                continue
            shape, periodic = experiment['instance']['shape'], experiment['instance']['periodic']
            session = worker.numerical_session
            with np.load(session.root/result['arrays']['resource'], allow_pickle=False) as archive:
                energies = archive['energies'].copy()
                states = archive['states' if 'states' in archive.files else 'eigenvectors'].copy()
            residuals = np.linalg.norm(ed_size_controls.rectangular_action(family, shape, periodic, states, seed=seed)
                                       -states*energies, axis=0)
            check['maximum_independent_residual'] = float(np.max(residuals))
            check['dimension'], check['returned_count'] = states.shape
            check['dtype'] = str(states.dtype)
            if states.dtype not in (np.dtype('float64'), np.dtype('complex128')) or energies.dtype != np.dtype('float64'):
                check['errors'].append({'kind': 'non_double_archive'})
            if np.max(residuals/(1+np.abs(energies))) > policy['quality_tolerance']:
                check['errors'].append({'kind': 'independent_residual_failed'})
            if family in ('square_ising_ordered', 'square_ising_paramagnet', 'square_plaquette_field', 'square_qutrit_chiral'):
                case = ed_size_controls.rectangular_case(family, shape, periodic, seed=seed, max_dimension=4096)
                values = case['oracle_values']
                if result.get('low_energy_archive'):
                    summary = json.loads(session.resources[result['summary']['resource']])
                    assessed = ed_qualification.assess_case(case, SimpleNamespace(energies=energies, states=states,
                                                                                 summary=lambda: summary))
                    check['errors'].extend(assessed['errors'])
                    check['accepted_counts'] = assessed['accepted_counts']
            else:
                values = ed_size_controls.rectangular_spectrum(family, shape, periodic, seed=seed)
            check['maximum_indexed_energy_error'] = float(np.max(np.abs(energies-values[:len(energies)])))
            rounding = 128*np.finfo(np.float64).eps*max(1., float(np.max(np.abs(values))))
            check['reference_ground_count'] = int(np.sum(np.abs(values-values[0]) <= rounding))
            check['reference_energy_resolution'] = rounding
            if len(energies) == len(values) and check['maximum_indexed_energy_error'] > float(np.max(residuals))+rounding:
                check['errors'].append({'kind': 'complete_reference_spectrum_mismatch'})
            prefix = json.loads(session.resources[result['prefixes']['resource']])
            accepted = [p['q'] for p in prefix['prefixes'] if p.get('gap_assessment', {}).get('subspace_supported')]
            check['accepted_counts'] = accepted
            if result.get('low_energy_archive') and not any(q >= check['reference_ground_count'] for q in accepted):
                check['errors'].append({'kind': 'complete_low_manifold_not_recovered'})
            for q in accepted:
                gap = values[q]-values[q-1] if q < len(values) else None
                radius = float(np.linalg.norm(residuals[:q]))
                if np.max(np.abs(energies[:q]-values[:q])) > radius+rounding:
                    check['errors'].append({'kind': 'accepted_prefix_misses_reference_levels', 'q': q})
                if gap is not None and gap <= rounding:
                    check['errors'].append({'kind': 'accepted_degenerate_boundary', 'q': q})
            check['status'] = 'failed' if check['errors'] else 'passed'
            checks.append(check)
        rows.append({'family': family, 'seed': seed, 'directory': root.name, 'comparison': comparison,
                     'fits': fits, 'checks': checks})
        (root/'qualification.json').write_text(json.dumps(rows[-1], indent=2, allow_nan=False)+'\n')
    failures = Counter(error['kind'] for row in rows for check in row['checks'] for error in check['errors'])
    report = {'status': 'failed' if failures else 'passed', 'planned': sum(len(s['instances']) for s in studies),
              'completed': sum(len(s['checks']) for s in rows), 'failure_counts': dict(failures), 'studies': rows,
              'elapsed_seconds': time.monotonic()-started,
              'scope': 'public numerical-tool physical studies and independent finite checks; no phase verdict'}
    (output/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--geometry', action='store_true', help='Use physical rectangular controls with shared ED options.')
    parser.add_argument('--study', action='store_true', help='Run shared public-tool geometry studies and independent checks.')
    args = parser.parse_args()
    if args.geometry and args.study:
        parser.error('Choose a qualification campaign or a public-tool study.')
    run = geometry_studies if args.study else geometry_campaign if args.geometry else campaign
    result = run(args.output, **json.loads(Path(args.plan).read_text()))
    print(json.dumps({key: result[key] for key in ['status', 'planned', 'completed', 'failure_counts']}), flush=True)
    raise SystemExit(0 if result['status'] == 'passed' else 1)


if __name__ == '__main__':
    main()
