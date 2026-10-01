"""Physical execution, failure retention and access controls for the numerical role."""

from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.realization import dense_reference as dense, numerical_program as numerical


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
POLICY = {"max_dimension": 256, "max_cells": 8, "max_runs": 3, "quality_tolerance": 1e-9}


def bell_dimer_model(*, z_field=0.):
    doc = load(EXAMPLES/'binary-cell.json')
    doc['local_spaces']['Q']['operators'].update({
        'x': {'matrix': [[0, 1], [1, 0]]}, 'z': {'matrix': [[1, 0], [0, -1]]}})
    doc['terms'] = [{'id': op, 'domain': 'cells', 'coefficient': -1,
                    'operators': [['Q', op, 'a'], ['Q', op, 'b']]} for op in ('x', 'z')]
    if z_field:
        doc['terms'].extend({'id': 'field_'+factor, 'domain': 'cells', 'coefficient': -z_field,
                             'operators': [['Q', 'z', factor]]} for factor in ('a', 'b'))
    doc['instance']['parameters'] = {}
    return doc


class NumericalProgramTest(unittest.TestCase):
    def test_region_sets_compose_with_estimation_comparison_and_history(self):
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        p = self.call('create_experiment', shape=[3, 1])['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        options = dict(experiment_id=p, qs=[1], reason='Compare the same physical region sets.')
        session = self.worker.numerical_session
        for kind, regions in [('entanglement', [[2, 0]]), ('tee', [[2, 0], [1], [3]])]:
            args = dict(options, kind=kind, regions=regions)
            if kind == 'tee':
                args['construction'] = 'kitaev_preskill'
            preview = self.call('estimate_measurement', **args)
            first = self.call('measure', **args)
            second = self.call('measure', **{**args, 'regions': [sorted(r) for r in regions]})
            a, b = [json.loads(session.resources[r['resource']]) for r in (first, second)]
            self.assertEqual(first['status'], 'computed')
            self.assertEqual(first['request'], preview['request'])
            self.assertEqual(a['result'], b['result'])
            samples = [{'measurement': r['resource'], 'state_index': 1,
                        **({'region_index': 0} if kind == 'entanglement' else {})} for r in (first, second)]
            self.call('compare_measurements', samples=samples, comparison='refinement',
                quantity='entropy_nats' if kind == 'entanglement' else 'gamma_estimate_nats',
                correspondence='Identical sets and physical state, with reordered input members.',
                reason='Set order must not change the physical comparison.')
        for regions in ([[0, 0]], [[0, 2], [2, 0]], [[6]], [list(range(6))]):
            with self.assertRaises(WorkerRefused):
                self.call('measure', **options, kind='entanglement', regions=regions)
        self.call('analyze', observations='Equivalent regions computed.', limitations='No phase inference.', next_questions='None.')
        self.worker.checkpoint()
        history = blind_history(reopen_numerical(self.worker.run_root, session.document), session.document)
        numerical.prepare_task(self.source, self.root/'history-input', {**POLICY, 'max_runs': 0},
                               history=history, history_run=self.worker.run_root)
        later = Worker(self.root/'history-run', 'numerical-study', numerical_task=self.root/'history-input')
        with patch.object(dense, 'solve', side_effect=AssertionError('Retained measurements must not solve')):
            answer = later.dispatch('numerical-study.measure', dict(options,
                experiment_id='history/s0001/'+p, kind='tee', regions=[[2, 0], [1], [3]], construction='kitaev_preskill'))
        self.assertEqual(answer['status'], 'computed')

    def test_gate_order_is_validated_before_loading_without_reordering_the_matrix(self):
        from autotqft.realization import observables as obs
        p = self.call('create_experiment')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        cnot = np.eye(4, dtype=np.float64)[[0, 1, 3, 2]]
        args = dict(experiment_id=p, kind='mapping_class', qs=[1],
            action=[{'factor_indices': [1, 0], 'matrix': obs.matrix_record(cnot)}],
            mapping_class='identity', cycle_action=[[1, 0], [0, 1]], framing='Coordinate test only.',
            reason='An ordered tensor is not a region set.')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state loading')):
            for verb in ('estimate_measurement', 'measure'):
                with self.assertRaisesRegex(WorkerRefused, r'action\[0\].factor_indices'):
                    self.call(verb, **args)
        self.assertEqual(args['action'][0]['factor_indices'], [1, 0])

    def native_control(self, method):
        import subprocess, sys
        # Real and complex PETSc builds cannot share one initialized process.
        # Inherit the job's thread environment; do not cast H to fit prior tests.
        result = subprocess.run([sys.executable, '-m', 'unittest',
            'autotqft.realization.numerical_program_test.NumericalProgramTest.'+method],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)

    def mixed_method_union(self):
        from autotqft.realization.translation_sectors_test import periodic_model
        document, charges = periodic_model('spinless_fermion', (8,), complex_hopping=True)
        self.source = self.root/'mixed-method-model.json'
        self.source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(self.source, self.root/'mixed-method-input',
            {**POLICY, 'memory_bytes': 2**30})
        self.worker = Worker(self.root/'mixed-method-run', 'numerical-study',
                             numerical_task=self.root/'mixed-method-input')
        experiment_ids = []
        for momentum in (0, 1):
            options = {} if momentum == 0 else {'method': 'matrix_free', 'low_energy': {
                'dense_pilot_max_dimension': 1, 'initial_count': 2, 'minimum_count': 2,
                'max_count': 4, 'memory_bytes': 2**29}}
            experiment_id = self.call('create_experiment', sector={'charges': charges, 'label': [4],
                'translation': {'axes': [0], 'momenta': [momentum]}}, **options)
            self.assertEqual(self.call('run', experiment_id=experiment_id['experiment_id'])['status'], 'computed')
            experiment_ids.append(experiment_id)
        session = self.worker.numerical_session
        count = sum(len(json.loads(session.resources[session.runs[p['experiment_id']]['summary']['resource']])['energies'])
                    for p in experiment_ids)
        union = self.call('compare_sectors', experiment_ids=[p['experiment_id'] for p in experiment_ids], charge_label=[4],
            qs=[count], memory_bytes=2**30, reason='Retain complete-sector and iterative sources together.')
        levels = json.loads(session.resources[union['resource']])['result']['levels']
        indices = [next(i+1 for i, row in enumerate(levels) if row['source'] == p['experiment_id']) for p in experiment_ids]
        self.assertEqual([p['method'] for p in experiment_ids], ['complete_sector_reference', 'iterative_low_energy'])
        return experiment_ids, union, count, indices

    def chern_worker(self, *, spectator=5):
        document = deepcopy(self.document)
        document['local_spaces']['Q']['operators'].update({
            'x': {'matrix': [[0, 1], [1, 0]]},
            'y': {'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]},
            'z': {'matrix': [[1, 0], [0, -1]]}})
        def trigonometric(name, sine=False):
            phase = {'phase_pi': {'parameter': name}}
            return {'multiply': [{'complex': [0, {'rational': [-1, 2]}]} if sine else {'rational': [1, 2]},
                {'add': [phase, {'multiply': [-1, {'conjugate': phase}]} if sine else {'conjugate': phase}]}]}
        coefficients = [trigonometric('x', True), trigonometric('y', True),
                        {'add': [-1, trigonometric('x'), trigonometric('y')]}]
        document['terms'] = [{'id': name, 'domain': 'cells', 'coefficient': value,
            'operators': [['Q', name, 'a']]} for name, value in zip(('x', 'y', 'z'), coefficients)]
        document['terms'].append({'id': 'spectator', 'domain': 'cells', 'coefficient': spectator,
                                  'operators': [['Q', 'n', 'b']]})
        document['instance'].update(shape=[1, 1], parameters={'x': 0, 'y': 0})
        source = self.root/'chern.json'
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root/'chern-input', {**POLICY, 'max_runs': 100})
        self.worker = Worker(self.root/'chern-run', 'numerical-study', numerical_task=self.root/'chern-input')
        self.chern_parameters = list(self.worker.numerical_session.document['instance']['parameters'])

    def chern_plans(self, n):
        grid = []
        for i in range(n):
            row = []
            for j in range(n):
                p = self.call('create_experiment', parameters=dict(zip(self.chern_parameters,
                    [{'rational': [2*i, n]}, {'rational': [2*j, n]}])), reason='Resolve a periodic two-parameter physical family.')
                self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'computed')
                row.append(p['experiment_id'])
            grid.append(row)
        return grid

    def test_public_chern_grid_binds_periodic_family_and_complete_spectra(self):
        from autotqft.realization import low_energy
        from autotqft.realization.study_handoff import reopen_numerical
        self.chern_worker()
        session = self.worker.numerical_session
        for n in (3, 6):
            grid = self.chern_plans(n)
            with patch.object(dense, 'solve', side_effect=AssertionError('No ED during Chern measurement')), \
                 patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No iterative solve')):
                ref = self.call('measure', experiment_id=grid[0][0], kind='chern', qs=[1], grid_experiment_ids=grid,
                    grid_parameters=self.chern_parameters, periods=[2, 2], memory_bytes=2**30,
                    reason='Compare physical periodic grids against the independent degree of the two-band map.')
            self.assertEqual(ref['status'], 'computed')
            value = json.loads(session.resources[ref['resource']])
            self.assertEqual(value['result']['chern_integer'], -1)
            self.assertEqual(value['result']['sampled_subspace_status'], 'conditional_estimates_satisfied')
            self.assertEqual(value['result']['periodic_identification']['status'], 'exact_sampled_seams')
            self.assertEqual(len(value['source_grid']), n*n)
            self.assertIsNone(value['result']['continuum_chern_number'])
        self.call('analyze', observations='Two grids recover the finite two-band invariant and retain the sampled gaps.',
            limitations='This is a kernel/consumer control, not an intrinsic many-body topological phase.',
            next_questions='Interacting response and finite-size, geometry, and mesh dependence.')
        self.worker.checkpoint()
        with patch.object(dense, 'solve', side_effect=AssertionError('No ED on reopen')):
            reopened = reopen_numerical(self.worker.run_root, session.document)
            self.assertEqual(len(reopened['measurements']), 2)
        bad = deepcopy(value)
        bad['source_grid'][1], bad['source_grid'][2] = bad['source_grid'][2], bad['source_grid'][1]
        ledger = deepcopy(session.ledger)
        altered = {'resource': 'measurements/m0001.json', **numerical.binding(numerical.encoded(bad))}
        ledger['measurements'] = [altered]
        with self.assertRaisesRegex(ValueError, 'computed path order'):
            numerical.read_derived(None, ledger, lambda r: bad if r == altered else
                json.loads(session.resources[r['resource']]), ledger['input_bindings'])
        from autotqft.realization.study_handoff import blind_history
        original = self.worker
        numerical.prepare_task(self.root/'chern.json', self.root/'chern-history-input',
            {**POLICY, 'max_runs': 0}, history=blind_history(reopened, session.document), history_run=original.run_root)
        self.worker = Worker(self.root/'chern-history-run', 'numerical-study', numerical_task=self.root/'chern-history-input')
        with patch.object(dense, 'solve', side_effect=AssertionError('No new ED in historical response')):
            historical = [['history/s0001/'+p for p in row] for row in grid]
            ref = self.call('measure', experiment_id=historical[0][0], kind='chern', qs=[1], grid_experiment_ids=historical,
                grid_parameters=self.chern_parameters, periods=[2, 2], memory_bytes=2**30,
                reason='Reuse every original frame, with ordered historical bindings.')
            payload = json.loads(self.worker.numerical_session.resources[ref['resource']])
            self.assertEqual(payload['result']['chern_integer'], -1)
            self.call('analyze', observations='The retained periodic response is reproduced without new ED.',
                limitations='Reuse is not independent numerical qualification.', next_questions='Measure another physical family.')
            self.worker.checkpoint()
            self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 1)

    def test_chern_refuses_nonperiodic_seams_bad_grid_and_preserves_unresolved_span(self):
        self.chern_worker(spectator=0)
        grid = self.chern_plans(3)
        defaults = dict(experiment_id=grid[0][0], kind='chern', qs=[1], grid_experiment_ids=grid,
            grid_parameters=self.chern_parameters, periods=[2, 2], memory_bytes=2**30,
            reason='Keep unresolved multiplets and incorrect boundary declarations visible.')
        for overrides in ({'periods': [1, 2]}, {'grid_experiment_ids': [grid[0], grid[1][:-1]]},
                          {'grid_parameters': self.chern_parameters[::-1]}, {'periods': [2, 0]}):
            with self.assertRaises((ValueError, WorkerRefused)):
                self.call('measure', **{**defaults, **overrides})
        # A noninteger period larger than the sampled interval passes grid
        # geometry but cannot identify H across the seam.
        unavailable = self.call('measure', **{**defaults, 'periods': [3, 2]})
        self.assertEqual(unavailable['status'], 'unavailable')
        ref = self.call('measure', **defaults)
        value = json.loads(self.worker.numerical_session.resources[ref['resource']])['result']
        self.assertEqual(value['sampled_subspace_status'], 'unresolved')
        ref = self.call('measure', **{**defaults, 'qs': [2]})
        value = json.loads(self.worker.numerical_session.resources[ref['resource']])['result']
        self.assertEqual(value['sampled_subspace_status'], 'conditional_estimates_satisfied')
        self.assertEqual(value['chern_integer'], -2)

    def berry_worker(self, *, spectator=3, max_runs=100):
        document = deepcopy(self.document)
        document['local_spaces']['Q']['operators'].update({
            'x': {'matrix': [[0, 1], [1, 0]]},
            'y': {'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]},
            'z': {'matrix': [[1, 0], [0, -1]]}})
        document['terms'] = [{'id': name, 'domain': 'cells', 'coefficient': {'parameter': name},
                              'operators': [['Q', name, 'a']]} for name in ('x', 'y', 'z')]
        document['terms'].append({'id': 'spectator', 'domain': 'cells', 'coefficient': spectator,
                                  'operators': [['Q', 'n', 'b']]})
        document['instance'].update(shape=[1, 1], parameters={'x': 0, 'y': 0, 'z': -1})
        source = self.root/'berry.json'
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root/'berry-input', {**POLICY, 'max_runs': max_runs})
        self.worker = Worker(self.root/'berry-run', 'numerical-study', numerical_task=self.root/'berry-input')
        self.berry_parameters = [t['coefficient']['parameter'] for t in self.worker.numerical_session.document['terms'][:3]]

    def berry_path(self, steps, theta=.91):
        experiment_ids = []
        for phi in np.linspace(0., 2*np.pi, steps, endpoint=False):
            values = [-float(np.sin(theta)*np.cos(phi)), -float(np.sin(theta)*np.sin(phi)), -float(np.cos(theta))]
            p = self.call('create_experiment', parameters=dict(zip(self.berry_parameters, values)), reason='Resolve a physical parameter loop.')
            self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'computed')
            experiment_ids.append(p['experiment_id'])
        return experiment_ids+[experiment_ids[0]]

    def test_public_transport_converges_to_berry_phase_and_reopens_without_solvers(self):
        from autotqft.realization import observables as obs, low_energy, matrix_free
        from autotqft.realization.study_handoff import reopen_numerical
        import hashlib
        self.berry_worker()
        expected, errors = np.exp(-1j*np.pi*(1-np.cos(.91))), []
        for steps in (8, 16, 32):
            experiment_ids = self.berry_path(steps)
            session = self.worker.numerical_session
            paths = [session.root/session.runs[p]['arrays']['resource'] for p in experiment_ids]
            original = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
            with patch.object(dense, 'solve', side_effect=AssertionError('No ED during transport')), \
                 patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No ED during transport')), \
                 patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No H assembly during transport')):
                measured = self.call('measure', experiment_id=experiment_ids[0], kind='transport', qs=[1], path_experiment_ids=experiment_ids,
                    memory_bytes=2**30, reason='Compare independently refined discrete geometric phases.')
            self.assertEqual(measured['status'], 'computed')
            payload = json.loads(session.resources[measured['resource']])
            value = payload['result']
            self.assertEqual(len(payload['source_path']), steps+1)
            self.assertEqual(value['gap_status'], 'positive_sampled_lower_estimates')
            self.assertEqual(value['sampled_subspace_status'], 'conditional_estimates_satisfied')
            errors.append(abs(obs.matrix_from_record(value['holonomy'])[0, 0]-expected))
            self.assertEqual(original, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in original})
        self.assertLess(errors[1], errors[0]/3.9)
        self.assertLess(errors[2], errors[1]/3.9)
        self.call('analyze', observations='Discrete phases converge quadratically to the analytic spin phase.',
            limitations='This one-spin control is not a many-body phase or modular matrix.', next_questions='Non-Abelian and interacting paths.')
        self.worker.checkpoint()
        with patch.object(dense, 'solve', side_effect=AssertionError('No ED on reopen')):
            self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 3)

    def test_interacting_transport_converges_to_projected_rotation_generator(self):
        from scipy import linalg
        from autotqft.realization import observables as obs, ed_qualification
        from autotqft.realization.study_handoff import reopen_numerical
        document = deepcopy(self.document)
        x = np.array([[0., 1.], [1., 0.]])
        y = np.array([[0., -1j], [1j, 0.]], np.complex128)
        z = np.diag([1., -1.])
        for name, matrix in zip(('x', 'y', 'z'), (x, y, z)):
            document['local_spaces']['Q']['operators'][name] = {'matrix': [
                [float(value.real) if not value.imag else {'complex': [float(value.real), float(value.imag)]}
                 for value in row] for row in matrix]}
        terms = [{'id': axis, 'domain': 'cells', 'coefficient': strength,
                  'operators': [['Q', axis, 'a'], ['Q', axis, 'b']]}
                 for axis, strength in (('x', .4), ('y', .4), ('z', .8))]
        for site, field in (('a', .3), ('b', -.4)):
            terms.append({'id': 'z'+site, 'domain': 'cells', 'coefficient': field,
                          'operators': [['Q', 'z', site]]})
            for axis in ('x', 'y'):
                terms.append({'id': axis+site, 'domain': 'cells', 'coefficient': {'parameter': axis+site},
                              'operators': [['Q', axis, site]]})
        document['terms'] = terms
        document['instance'].update(shape=[1, 1], parameters={'xa': .7, 'ya': 0, 'xb': .2, 'yb': 0})
        source = self.root/'interacting.json'
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root/'interacting-input', {**POLICY, 'max_runs': 64})
        self.worker = Worker(self.root/'interacting-run', 'numerical-study', numerical_task=self.root/'interacting-input')
        session = self.worker.numerical_session
        fields = [t['coefficient']['parameter'] for t in session.document['terms']
                  if isinstance(t['coefficient'], dict) and 'parameter' in t['coefficient']]
        identity = np.eye(2)
        h0 = (.4*(np.kron(x, x)+np.kron(y, y))+.8*np.kron(z, z)
              +.7*np.kron(x, identity)+.2*np.kron(identity, x)
              +.3*np.kron(z, identity)-.4*np.kron(identity, z)).real
        energies, reference = linalg.eigh(h0)
        generator = np.diag([1., 0., 0., -1.])
        self.assertGreater(np.linalg.svd(reference[:, 0].reshape(2, 2), compute_uv=False)[-1]**2, .1)
        experiment_ids, start = [], None
        for phi in np.linspace(0., 2*np.pi, 64, endpoint=False):
            parameters = dict(zip(fields, [.7*np.cos(phi), .7*np.sin(phi), .2*np.cos(phi), .2*np.sin(phi)]))
            p = self.call('create_experiment', parameters=parameters, reason='Refine an interacting physical rotation loop.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            frame = numerical.retained_frame(session, p, 2**30)
            expected = np.exp(-1j*phi*np.diag(generator))[:, None]*reference
            compared = ed_qualification.assess_eigenpairs(frame.energies, frame.states, energies, expected,
                requested_count=4, energy_tolerance=2e-12, subspace_tolerance=1e-10, cluster_tolerance=1e-10)
            self.assertEqual(compared['status'], 'passed', compared)
            if start is None:
                start = frame.states.copy()
                self.assertEqual(frame.states.dtype, np.float64)
            elif len(experiment_ids) == 1:
                self.assertEqual(frame.states.dtype, np.complex128)
            experiment_ids.append(p)
        errors = {q: [] for q in (1, 2)}
        for q in errors:
            # U(phi)=exp(-i phi G), U(2pi)=I. The finite bundle holonomy is
            # exp(2pi i V0^* G V0), including off-diagonal non-Abelian mixing.
            expected = linalg.expm(2j*np.pi*(start[:, :q].conj().T @ generator @ start[:, :q]))
            for stride in (4, 2, 1):
                path = experiment_ids[::stride]+experiment_ids[:1]
                measured = self.call('measure', experiment_id=path[0], path_experiment_ids=path, qs=[q], kind='transport',
                    memory_bytes=2**30, reason='Compare discrete interacting holonomy under mesh refinement.')
                self.assertEqual(measured['status'], 'computed')
                value = json.loads(session.resources[measured['resource']])['result']
                self.assertEqual(value['sampled_subspace_status'], 'conditional_estimates_satisfied')
                errors[q].append(float(linalg.norm(obs.matrix_from_record(value['holonomy'])-expected, 2)))
            self.assertLess(errors[q][1], errors[q][0]/3.8)
            self.assertLess(errors[q][2], errors[q][1]/3.8)
            self.assertLess(errors[q][2], .002)
        self.call('analyze', observations='Interacting scalar and two-state holonomies converge to their independently assembled rotation-generator result.',
            limitations='This finite parameter loop is not a physical modular transformation or a topological phase.',
            next_questions='Larger interacting geometries and paths without a known rotation relation.')
        self.worker.checkpoint()
        self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 6)

    def test_public_transport_retains_nonabelian_endpoint_and_each_path_binding(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import read_file
        self.berry_worker(spectator=0)
        experiment_ids = self.berry_path(8)
        session = self.worker.numerical_session
        gate = np.diag(np.array([1., 1j], np.complex128))
        gauge = np.array([[1., 1j], [1j, 1.]], np.complex128)/np.sqrt(2.)
        ref = self.call('measure', experiment_id=experiment_ids[0], kind='transport', qs=[2], path_experiment_ids=experiment_ids,
            state_coefficients=obs.matrix_record(gauge),
            action=[{'factor_indices': [1], 'matrix': obs.matrix_record(gate)}], memory_bytes=2**30,
            reason='Retain a physical endpoint rotation in a degenerate bundle.')
        self.assertEqual(ref['status'], 'computed')
        payload = json.loads(session.resources[ref['resource']])
        self.assertEqual(payload['result']['action_convention'], numerical.ACTION_CONVENTION)
        frames = [numerical.retained_frame(session, p, 2**30).states[:, :2] for p in experiment_ids]
        spin = [np.array([np.cos(.91/2), np.exp(1j*phi)*np.sin(.91/2)])
                for phi in np.linspace(0, 2*np.pi, 9)]
        phase = np.prod([np.vdot(a, b).conjugate()/abs(np.vdot(a, b)) for a, b in zip(spin, spin[1:])])
        projected = frames[0].conj().T @ np.kron(np.eye(2), gate) @ frames[0]
        np.testing.assert_allclose(obs.matrix_from_record(payload['result']['holonomy']), phase*gauge.conj().T @ projected @ gauge, atol=2e-14)
        self.assertEqual(payload['result']['sampled_subspace_status'], 'conditional_estimates_satisfied')

        def check(value):
            ledger = deepcopy(session.ledger)
            ledger['measurements'] = [{'resource': ref['resource'], **numerical.binding(numerical.encoded(value))}]
            def read(reference):
                if reference['resource'] == ref['resource']:
                    return value
                return json.loads(read_file(session.root, reference['resource'], reference))
            numerical.read_derived(None, ledger, read, ledger['input_bindings'])

        check(payload)
        for change in ('order', 'dropped', 'spectral', 'assessment', 'count'):
            altered = deepcopy(payload)
            if change == 'order':
                altered['source_path'][1:3] = reversed(altered['source_path'][1:3])
            elif change == 'dropped':
                del altered['source_path'][2]
            elif change == 'spectral':
                altered['source_path'][2]['spectral_evidence_reference'] = session.runs[experiment_ids[1]]['prefixes']
            elif change == 'assessment':
                altered['result']['sampled_evidence'][2]['gap_assessment']['gap_lower_estimate'] += 1.
            else:
                altered['request']['qs'] = [1]
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'Transport'):
                check(altered)

    def test_public_physical_action_distinguishes_a_three_cycle_from_its_inverse(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import reopen_numerical
        document = deepcopy(self.document)
        document['lattice']['basis'] = [
            {'id': name, 'position': [{'rational': [i, 3]}, 0]}
            for i, name in enumerate(('a', 'b', 'c'))]
        document['assignment'] = dict.fromkeys(('a', 'b', 'c'), 'Q')
        document['domains'] = {'sites': {'members': ['s'], 'patterns': [
            {'id': name, 'members': {'s': {'basis': name, 'offset': [0, 0]}}}
            for name in ('a', 'b', 'c')]}}
        document['terms'] = [{'id': 'zero', 'domain': 'sites', 'coefficient': 0,
                              'operators': [['Q', 'n', 's']]}]
        document['instance'].update(shape=[1, 1], parameters={})
        source = self.root/'three-cycle.json'
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root/'cycle-input', POLICY)
        self.worker = Worker(self.root/'cycle-run', 'numerical-study', numerical_task=self.root/'cycle-input')
        experiment_id = self.call('create_experiment', reason='Full eight-dimensional coordinate-action control.')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=experiment_id)['status'], 'computed')
        session = self.worker.numerical_session
        states = numerical.retained_frame(session, experiment_id, 2**29).states
        permutation = np.zeros((8, 8), dtype=np.float64)
        permutation[[0, 4, 1, 5, 2, 6, 3, 7], np.arange(8)] = 1.
        # Destination digits are (old c, old a, old b): |100> goes to |010>.
        self.assertEqual(int(np.argmax(permutation[:, 4])), 2)
        values = []
        for order, expected in (([2, 0, 1], permutation), ([1, 2, 0], permutation.T)):
            measured = self.call('measure', experiment_id=experiment_id, kind='mapping_class', qs=[8],
                action=[{'factor_permutation': order}], mapping_class='coordinate control',
                cycle_action=[[1, 0], [0, 1]], framing='No topological interpretation is asserted.',
                memory_bytes=2**29, reason='Distinguish a non-involutive physical gather action and its inverse.')
            self.assertEqual(measured['status'], 'computed')
            value = json.loads(session.resources[measured['resource']])['result']
            matrix = obs.matrix_from_record(value['matrix'])
            np.testing.assert_allclose(matrix, states.conj().T@expected@states, atol=2e-14)
            self.assertEqual(value['action_convention'], numerical.ACTION_CONVENTION)
            values.append(matrix)
        self.assertGreater(np.linalg.norm(values[0]-values[1]), 1.)
        self.call('analyze', observations='Opposite three-cycle actions are distinct and retain their direction convention.',
            limitations='This checks coordinate semantics, not modular identification.', next_questions='None for this finite control.')
        self.worker.checkpoint()
        with patch.object(dense, 'solve', side_effect=AssertionError('No ED on completed-result reopening')):
            self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 2)

    def test_transport_refuses_incompatible_paths_and_keeps_unresolved_full_prefix(self):
        from autotqft.realization import observables as obs
        self.berry_worker(max_runs=10)
        experiment_ids = self.berry_path(2)
        defaults = dict(experiment_id=experiment_ids[0], kind='transport', qs=[1], path_experiment_ids=experiment_ids, memory_bytes=2**30,
                        reason='Adversarial path boundary control.')
        for changed in ({'path_experiment_ids': experiment_ids[1:]}, {'path_experiment_ids': experiment_ids[:-1]},
                        {'path_experiment_ids': [experiment_ids[0], 'absent', experiment_ids[0]]}, {'qs': [1, 2]},
                        {'state_coefficients': obs.matrix_record(np.eye(2))},
                        {'state_coefficients': obs.matrix_record(np.array([[.5]]))}, {'mapping_class': 'T'}):
            with self.subTest(changed=changed), self.assertRaises(WorkerRefused):
                self.call('measure', **{**defaults, **changed})
        other = self.call('create_experiment', shape=[1, 2], reason='Different physical factor geometry.')
        self.call('run', experiment_id=other['experiment_id'])
        with self.assertRaisesRegex(WorkerRefused, 'same geometry'):
            self.call('measure', **{**defaults, 'path_experiment_ids': [experiment_ids[0], other['experiment_id'], experiment_ids[0]]})
        full = self.call('measure', **{**defaults, 'qs': [4]})
        self.assertEqual(full['status'], 'computed')
        result = json.loads(self.worker.numerical_session.resources[full['resource']])['result']
        self.assertEqual(result['sampled_subspace_status'], 'unresolved')
        self.assertEqual(result['gap_status'], 'unassessed')
        self.assertTrue(all(p['gap_assessment']['gap_lower_estimate'] is None for p in result['sampled_evidence']))

    def test_transport_preserves_singular_link_and_endpoint_leakage_failures(self):
        from autotqft.realization import observables as obs
        self.berry_worker()
        north = self.call('create_experiment', reason='Positive-pole frame.')['experiment_id']
        self.call('run', experiment_id=north)
        south = self.call('create_experiment', parameters={self.berry_parameters[2]: 1}, reason='Orthogonal negative-pole frame.')['experiment_id']
        self.call('run', experiment_id=south)
        defaults = dict(experiment_id=north, kind='transport', qs=[1], memory_bytes=2**30, reason='Do not repair a failed physical path.')
        singular = self.call('measure', **defaults, path_experiment_ids=[north, south, north])
        value = json.loads(self.worker.numerical_session.resources[singular['resource']])['result']
        self.assertEqual(value['status'], 'unresolved_singular_link')
        self.assertIsNone(value['holonomy'])
        self.assertEqual(len(value['sampled_evidence']), 3)
        angle = .2
        gate = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]], np.float64)
        leaked = self.call('measure', **defaults, path_experiment_ids=[north, north],
            action=[{'factor_indices': [0], 'matrix': obs.matrix_record(gate)}])
        value = json.loads(self.worker.numerical_session.resources[leaked['resource']])['result']
        self.assertEqual(value['status'], 'unresolved_endpoint_subspace')
        self.assertAlmostEqual(value['endpoint_leakage_frobenius'], np.sin(angle), places=13)

    def test_transport_memory_loads_only_one_full_archive_at_a_time(self):
        import weakref
        experiments = []
        for _ in range(2):
            p = self.call('create_experiment', shape=[1, 1], reason='Measure allocation of a retained path.')['experiment_id']
            self.call('run', experiment_id=p)
            experiments.append(p)
        p = experiments[0]
        session = self.worker.numerical_session
        default = dict(experiment_id=p, kind='transport', path_experiment_ids=experiments*6, qs=[1], memory_bytes=2**30,
                       reason='Repeated point control of frame lifetime and preflight.')
        original, loaded = numerical.retained_frame, []
        def load(*args):
            self.assertTrue(all(ref() is None for ref in loaded))
            result = original(*args)
            loaded.append(weakref.ref(result.states))
            return result
        with patch.object(numerical, 'retained_frame', side_effect=load):
            result = self.call('measure', **default)
        self.assertEqual(result['status'], 'computed')
        self.assertEqual(len(loaded), 2)
        value = json.loads(session.resources[result['resource']])
        self.assertEqual([r['plan'] for r in value['source_path']], experiments*6)
        self.assertEqual(result['resource_estimate']['loaded_frame_bytes'], numerical._retained_frame_bytes(session, p))
        with patch.object(numerical, 'retained_frame', side_effect=load):
            small = self.call('measure', **{**default, 'memory_bytes': 1})
        self.assertEqual(small['status'], 'computed')
        self.assertEqual(len(loaded), 4)
        self.assertEqual(json.loads(session.resources[small['resource']])['result'],
                         json.loads(session.resources[result['resource']])['result'])

    def test_read_selects_bound_scientific_fields_without_scanning_native_history(self):
        planned = self.call('create_experiment', shape=[1, 1], reason='Read complete selected result fields.')
        computed = self.call('run', experiment_id=planned['experiment_id'])
        ref = computed['summary']
        before = self.worker.numerical_session.resources[ref['resource']]
        expected = json.loads(before)
        quality = self.call('read', resource=ref['resource'], json_path=['quality'])
        self.assertEqual(json.loads(quality['text']), expected['quality'])
        self.assertEqual(quality['member_count'], len(expected['quality']))
        keys = self.call('read', resource=ref['resource'], json_path=['quality'], keys_only=True)
        self.assertEqual(json.loads(keys['text']), list(expected['quality']))
        self.assertEqual(quality['sha256'], ref['sha256'])
        first = self.call('read', resource=ref['resource'], json_path=['energies'], characters=7)
        second = self.call('read', resource=ref['resource'], json_path=['energies'], offset=first['next_offset'])
        self.assertEqual(json.loads(first['text']+second['text']), expected['energies'])
        self.assertEqual(first['element_count'], len(expected['energies']))
        item = self.call('read', resource=ref['resource'], json_path=['energies', 0])
        self.assertEqual(json.loads(item['text']), expected['energies'][0])
        for path in (['energies', len(expected['energies'])], ['energies', '0'], ['absent']):
            with self.assertRaises(WorkerRefused):
                self.call('read', resource=ref['resource'], json_path=path)
        self.assertEqual(before, self.worker.numerical_session.resources[ref['resource']])

        # A failed multi-field read identifies the missing selection and a
        # valid parent. The caller can navigate original evidence, without a
        # guessed alias, partial successful response or another computation.
        with self.assertRaises(WorkerRefused) as refused:
            self.call('read', resource=ref['resource'],
                      json_paths=[['energies'], ['quality', 'absent']])
        self.assertIn('["quality", "absent"]', str(refused.exception))
        self.assertIn('json_path=["quality"]', str(refused.exception))
        parent = self.call('read', resource=ref['resource'], json_path=['quality'])
        self.assertEqual(parent['member_count'], len(expected['quality']))
        self.assertEqual(json.loads(parent['text']), expected['quality'])
        self.assertEqual(before, self.worker.numerical_session.resources[ref['resource']])

    def test_mixed_json_structure_reads_compose_without_altering_evidence(self):
        p = self.call('create_experiment', shape=[1, 1])['experiment_id']
        computed = self.call('run', experiment_id=p)
        resource = computed['summary']['resource']
        raw = self.worker.numerical_session.resources[resource]
        expected = json.loads(raw)
        inspected = self.call('read', resource=resource,
            json_paths=[['quality'], ['energies'], ['energies', 0]], keys_only=True)['selections']
        self.assertEqual([r['value_type'] for r in inspected], ['object', 'array', 'number'])
        self.assertEqual(json.loads(inspected[0]['text']), list(expected['quality']))
        self.assertEqual(inspected[1]['element_count'], len(expected['energies']))
        for item in inspected[1:]:
            self.assertEqual(json.loads(item['text']), [])
            self.assertTrue(item['keys_only'])
            self.assertEqual(item['sha256'], computed['summary']['sha256'])
        for path in (['energies'], ['energies', 0]):
            value = self.call('read', resource=resource, json_path=path)
            self.assertEqual(json.loads(value['text']),
                             expected['energies'] if len(path) == 1 else expected['energies'][0])
        with self.assertRaises(WorkerRefused) as refused:
            self.call('read', resource=resource, json_path=['energies', 'energy'])
        self.assertIn('append an integer index', str(refused.exception))
        resources = {r['resource']: r for r in self.call('describe')['resources']}
        self.assertTrue(resources[resource]['readable_as_text'])
        self.assertFalse(resources[computed['arrays']['resource']]['readable_as_text'])
        with self.assertRaises(WorkerRefused) as refused:
            self.call('read', resource=computed['arrays']['resource'])
        self.assertIn('Binary states are used through measure', str(refused.exception))
        self.assertEqual(raw, self.worker.numerical_session.resources[resource])

    def test_ed_invalid_measurement_options_name_the_kind_and_public_fields(self):
        p = self.call('create_experiment', shape=[1, 1])['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        valid = dict(experiment_id=p, kind='entanglement', qs=[1], regions=[[0]],
                     reason='Correct the request without changing the scientific calculation.')
        for field, value in [('other_experiment_id', p), ('tolerance', 1e-7), ('permutation_max_bond', 4)]:
            for operation in ('measure', 'estimate_measurement'):
                with self.subTest(field=field, operation=operation), \
                        patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load')), \
                        self.assertRaises(WorkerRefused) as refused:
                    self.call(operation, **valid, **{field: value})
                message = str(refused.exception)
                self.assertIn("kind='entanglement'", message)
                self.assertIn('ED', message)
                self.assertIn('does not accept: '+field, message)
                self.assertIn('Supported fields:', message)
                self.assertIn('experiment_id', message)
                self.assertNotIn('other_plan', message)
        self.assertFalse(self.worker.numerical_session.ledger.get('measurements'))
        preview = self.call('estimate_measurement', **valid)
        measured = self.call('measure', **valid)
        self.assertEqual(measured['status'], 'computed')
        self.assertEqual(preview['request'], measured['request'])

    def test_charge_shape_error_names_instantiated_factors_for_ed_and_mps(self):
        for method in ('dense', 'dmrg'):
            options = {'method': method}
            if method == 'dmrg':
                options['mps_options'] = {'max_sweeps': 2, 'trunc_params': {'chi_max': 4}}
            request = dict(shape=[2, 1], sector={'charges': [
                {'kind': 'sum', 'local_values': [[0, 1]]*5}], 'label': [2]}, **options)
            with self.subTest(method=method), self.assertRaises(WorkerRefused) as refused:
                self.call('create_experiment', **request)
            self.assertIn('5 rows', str(refused.exception))
            self.assertIn('4 physical factors', str(refused.exception))
            request['sector']['charges'][0]['local_values'].pop()
            p = self.call('create_experiment', **request)['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        self.assertEqual(len(self.worker.numerical_session.experiments), 2)

    def test_batch_read_preserves_scientific_values_and_refuses_partial_evidence(self):
        planned = self.call('create_experiment', shape=[1, 1], reason='Read several original spectral fields together.')
        computed = self.call('run', experiment_id=planned['experiment_id'])
        ref = computed['summary']
        original = self.worker.numerical_session.resources[ref['resource']]
        paths = [['energies'], ['energies', 0], ['quality']]
        batch = self.call('read', resource=ref['resource'], json_paths=paths)
        for path, page in zip(paths, batch['selections']):
            single = self.call('read', resource=ref['resource'], json_path=path)
            self.assertEqual(json.loads(page['text']), json.loads(single['text']))
            self.assertEqual(page['json_path'], path)
            self.assertEqual(page['sha256'], ref['sha256'])
            self.assertEqual(page['byte_count'], ref['byte_count'])
        for selection in ({'json_paths': [['energies'], ['absent']]},
                          {'json_paths': [[]], 'json_path': []}, {'json_paths': []},
                          {'json_paths': [[]]*9}, {'json_paths': [['energies', True]]}):
            with self.subTest(selection=selection), self.assertRaises(WorkerRefused):
                self.call('read', resource=ref['resource'], **selection)
        for key in ('../outside.json', 'inputs/category.json', computed['arrays']['resource']):
            with self.subTest(resource=key), self.assertRaises(WorkerRefused):
                self.call('read', resource=key, json_paths=[[]])
        self.assertEqual(original, self.worker.numerical_session.resources[ref['resource']])

    def test_batch_pages_fit_confined_host_and_preserve_complete_continuations(self):
        session = self.worker.numerical_session
        value = {'notes': ['🌌"\\\n'*9000]*8, 'failed_attempts': ['retained'], 'unresolved': None}
        ref = session.store('diagnostics/selected-data.json', numerical.encoded(value))
        batch = self.call('read', resource=ref['resource'],
                          json_paths=[['notes', i] for i in range(8)], characters=8000)
        self.assertLess(len(json.dumps(batch, ensure_ascii=False).encode('utf-8')), 50000)
        self.assertEqual(sum(len(page['text']) for page in batch['selections']), numerical.PAGE_CHARACTERS)
        page = batch['selections'][0]
        parts = [page['text']]
        while page['next_offset'] is not None:
            page = self.call('read', resource=ref['resource'], json_path=page['json_path'],
                             offset=page['next_offset'])
            parts.append(page['text'])
        self.assertEqual(json.loads(''.join(parts)), value['notes'][0])
        remaining = self.call('read', resource=ref['resource'],
                              json_paths=[['failed_attempts'], ['unresolved']])
        self.assertEqual([json.loads(page['text']) for page in remaining['selections']],
                         [['retained'], None])
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}'):
            bad = session.store('diagnostics/'+str(len(session.resources))+'.json', raw)
            with self.assertRaises(WorkerRefused):
                self.call('read', resource=bad['resource'], json_paths=[[], ['x']])

    def test_batch_read_uses_unused_space_without_changing_selected_evidence(self):
        session = self.worker.numerical_session
        value = {'quality': 'unresolved', 'observations': 'finite evidence\n' * 350,
                 'failed_attempts': ['preserved'], 'bulk_gap': None}
        ref = session.store('diagnostics/unequal-fields.json', numerical.encoded(value))
        paths = [[key] for key in value]
        for selected in (paths, list(reversed(paths))):
            batch = self.call('read', resource=ref['resource'], json_paths=selected)
            self.assertLessEqual(sum(len(p['text']) for p in batch['selections']),
                                 numerical.PAGE_CHARACTERS)
            for path, page in zip(selected, batch['selections']):
                self.assertIsNone(page['next_offset'])
                self.assertEqual(json.loads(page['text']), value[path[0]])
                self.assertEqual(page['sha256'], ref['sha256'])
                self.assertEqual(page['byte_count'], ref['byte_count'])
        # An explicit per-selection request remains a ceiling after redistribution.
        batch = self.call('read', resource=ref['resource'], json_paths=paths,
                          characters=17)
        for path, first in zip(paths, batch['selections']):
            self.assertLessEqual(len(first['text']), 17)
            pieces, page = [first['text']], first
            while page['next_offset'] is not None:
                page = self.call('read', resource=ref['resource'], json_path=path,
                                 offset=page['next_offset'])
                pieces.append(page['text'])
            self.assertEqual(json.loads(''.join(pieces)), value[path[0]])

    def test_batch_read_divides_remaining_space_between_unfinished_values(self):
        value = {'status': False, 'x': 'x' * 10000, 'y': 'y' * 10000}
        ref = self.worker.numerical_session.store('diagnostics/long-fields.json', numerical.encoded(value))
        batch = self.call('read', resource=ref['resource'], json_paths=[[k] for k in value])
        pages = batch['selections']
        self.assertEqual(sum(len(p['text']) for p in pages), numerical.PAGE_CHARACTERS)
        self.assertIsNone(pages[0]['next_offset'])
        self.assertLessEqual(abs(len(pages[1]['text']) - len(pages[2]['text'])), 1)
        for key, page in zip(('x', 'y'), pages[1:]):
            rest = self.call('read', resource=ref['resource'], json_path=[key],
                             offset=page['next_offset'])
            self.assertIsNone(rest['next_offset'])
            self.assertEqual(json.loads(page['text'] + rest['text']), value[key])

    def test_modular_measurements_retain_mes_dependencies_and_explicit_physical_action(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import reopen_numerical
        planned = self.call('create_experiment', shape=[1, 1], reason='Exercise measurement evidence bindings.')
        computed = self.call('run', experiment_id=planned['experiment_id'])
        session = self.worker.numerical_session
        references = []
        for region, cycle in zip([[0], [1], [0]], [[1, 0], [0, 1], [1, 1]]):
            measured = self.call('measure', experiment_id=planned['experiment_id'], kind='mes', qs=[1], regions=[region],
                boundary_cycle=cycle, mes_options={'starts': 4, 'seed': 81}, memory_bytes=2**30,
                reason='One-column protocol control; these tiny cuts establish no topological interpretation.')
            self.assertEqual(measured['status'], 'computed')
            references.append({'measurement': measured['resource'], 'basis_index': 0, 'column_order': [0]})
        with patch.object(dense, 'solve', side_effect=AssertionError('Measurements cannot rediagonalize')):
            measured = self.call('measure', kind='modular_s',
                mes_bases=references, memory_bytes=2**30, reason='Check three-source entanglement interferometry accounting.')
            self.assertEqual(measured['status'], 'computed')
            payload = json.loads(session.resources[measured['resource']])
            self.assertEqual(len(payload['source_measurements']), 3)
            np.testing.assert_allclose(obs.matrix_from_record(payload['result']['S']), [[1.]], atol=1e-12)
            dimensions = payload['result']['dimension_candidates'][0]
            np.testing.assert_allclose(obs.matrix_from_record(dimensions['quantum_dimensions']), [[1.]], atol=1e-12)
            self.assertEqual(dimensions['error_status'], 'not_estimated')
            self.assertIsNone(dimensions['absolute_error_bounds'])
            mapping = self.call('measure', experiment_id=planned['experiment_id'], kind='mapping_class', qs=[1],
                action=[{'factor_indices': [0], 'matrix': obs.matrix_record(-np.eye(2))}],
                mapping_class='T', cycle_action=[[1, 1], [0, 1]], framing='Supplied phase only; no physical Dehn-twist qualification.',
                memory_bytes=2**30, reason='Preserve the phase of a submitted action without any polar or vacuum repair.')
            self.assertEqual(mapping['status'], 'computed')
            value = json.loads(session.resources[mapping['resource']])['result']
            np.testing.assert_allclose(obs.matrix_from_record(value['matrix']), [[-1.]], atol=1e-12)
            self.assertEqual(value['status'], 'computed_conditional')
            two = self.call('measure', kind='modular_s',
                mes_bases=references[:2], memory_bytes=2**30, reason='Two physical cuts retain unresolved label matching.')
            payload = json.loads(session.resources[two['resource']])
            self.assertEqual(len(payload['source_measurements']), 2)
            self.assertIsNone(payload['result']['S'])
            self.assertNotIn('dimension_candidates', payload['result'])
            np.testing.assert_allclose(obs.matrix_from_record(payload['result']['raw_overlap']), [[1.]], atol=1e-12)
            composite = self.call('measure', experiment_id=planned['experiment_id'], kind='mapping_class', qs=[1],
                action=[{'factor_permutation': [1, 0]}], mapping_class='T S^-1',
                cycle_action=[[-1, 1], [-1, 0]], framing='Declared composite-action convention only.',
                memory_bytes=2**30, reason='Preserve a generator product rather than labelling it a pure Dehn twist.')
            self.assertEqual(json.loads(session.resources[composite['resource']])['result']['declared_mapping_class'], 'T S^-1')
            generator = self.call('measure', kind='mapping_class',
                action=[{'factor_indices': [0], 'matrix': obs.matrix_record(-np.eye(2))}],
                mapping_class='U*S^-1', generator_product='U*S^-1', mes_bases=references[:1],
                cycle_action=[[1, -1], [1, 0]], framing='Algebra and binding control only; no physical rotation claim.',
                tolerance=1e-5, memory_bytes=2**30,
                reason='Retain a same-basis generator decomposition and its MES origin.')
            value = json.loads(session.resources[generator['resource']])
            self.assertEqual(value['result']['tolerance'], 1e-5)
            self.assertEqual(value['result']['projection']['tolerance'], 1e-5)
            self.assertEqual(value['source_measurements'][0]['resource'], references[0]['measurement'])
            self.assertIsNone(value['result']['T'])
            self.assertEqual(value['result']['conditional_candidate_count'], 1)
            self.assertEqual(value['result']['candidates'][0]['dimensions']['status'], 'conditional_S_ratios')
            np.testing.assert_allclose(obs.matrix_from_record(value['result']['candidates'][0]['U']), [[-1.]], atol=1e-12)
            np.testing.assert_allclose(obs.matrix_from_record(value['result']['candidates'][0]['relative_twist']), [[1.]], atol=1e-12)
            direct = self.call('measure', kind='mapping_class',
                action=[{'factor_indices': [0], 'matrix': obs.matrix_record(-np.eye(2))}],
                mapping_class='S', generator_product='S', mes_bases=references[:1],
                cycle_action=[[0, -1], [1, 0]], framing='Algebra control, not a physical rotation.',
                tolerance=1e-5, memory_bytes=2**30, reason='Direct S must preserve the measured common phase without inventing T.')
            candidate = json.loads(session.resources[direct['resource']])['result']['candidates'][0]
            np.testing.assert_allclose(obs.matrix_from_record(candidate['S']), [[1.]], atol=1e-12)
            np.testing.assert_allclose(obs.matrix_from_record(candidate['common_action_phase']), [[-1.]], atol=1e-12)
            self.assertNotIn('relative_twist', candidate)
            self.assertNotIn('U', candidate)
        analysis = {'observations': 'Measurement dependencies and phases retained.',
                    'limitations': 'One-state protocol test, not modular physics.',
                    'next_questions': 'Physical finite-model qualification.'}
        selected = {'measurement': generator['resource'], 'vacuum_column': 0,
                    'reason': 'The one-dimensional control has one column; no physical phase claim.'}
        for invalid in ([{**selected, 'measurement': two['resource']}],
                        [{**selected, 'measurement': mapping['resource']}],
                        [{**selected, 'vacuum_column': 2}], [selected, selected]):
            with self.assertRaises(WorkerRefused):
                self.call('analyze', **analysis, modular_interpretations=invalid)
            self.assertFalse(session.frozen)
        original = session.resources[generator['resource']]
        self.call('analyze', **analysis, modular_interpretations=[selected,
            {**selected, 'measurement': direct['resource']}])
        interpreted = json.loads(session.resources['analysis.json'])['modular_interpretations']
        np.testing.assert_allclose(obs.matrix_from_record(interpreted[0]['S']), [[1.]], atol=1e-12)
        np.testing.assert_allclose(obs.matrix_from_record(interpreted[0]['relative_twist']), [[1.]], atol=1e-12)
        self.assertIsNone(interpreted[1]['relative_twist'])
        self.assertEqual(session.resources[generator['resource']], original)
        self.worker.checkpoint()
        self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 9)
        from autotqft.realization.study_handoff import blind_history
        history = blind_history(reopen_numerical(self.worker.run_root, session.document), session.document)
        old = history['studies'][0]
        changed = json.loads(old['files']['analysis.json'])
        changed['modular_interpretations'][0]['scope'] = 'Original finite interpretation; source defects remain.'
        changed['modular_interpretations'][0]['dimensions']['scope'] = 'Original ratios, not independent entropy.'
        raw = numerical.encoded(changed)
        old['files']['analysis.json'] = raw.decode()
        old['analysis'].update(numerical.binding(raw))
        numerical.validate_history(history, session.document)
        changed['modular_interpretations'][0]['S'] = obs.matrix_record(np.array([[-1.]]))
        raw = numerical.encoded(changed)
        old['files']['analysis.json'] = raw.decode()
        old['analysis'].update(numerical.binding(raw))
        with self.assertRaisesRegex(ValueError, 'changed its selected modular data'):
            numerical.validate_history(history, session.document)
        with np.load(session.root/computed['arrays']['resource']) as arrays:
            self.assertEqual(arrays['states'].dtype, np.dtype('float64'))

    def test_cross_size_modular_data_use_declared_columns_and_reopen_without_states(self):
        from autotqft.realization import observables as obs, topological_observables as topo
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        doc = deepcopy(self.document)
        doc['local_spaces']['Q']['operators']['z'] = {'matrix': [[1, 0], [0, -1]]}
        doc['domains']['links'] = {'members': ['a', 'b'], 'patterns': [{'id': 'link',
            'members': {'a': {'basis': 'B', 'offset': [0, 0]}, 'b': {'basis': 'A', 'offset': [1, 0]}}}]}
        doc['terms'] = [{'id': name, 'domain': name, 'coefficient': {'multiply': [-1, {'parameter': 'J'}]},
                         'operators': [['Q', 'z', 'a'], ['Q', 'z', 'b']]} for name in ('cells', 'links')]
        doc['instance']['parameters'] = {'J': 1}
        self.source.write_bytes(numerical.encoded(doc))
        policy = {**POLICY, 'max_runs': 5}
        numerical.prepare_task(self.source, self.root/'size-input', policy)
        self.worker = Worker(self.root/'size-run', 'numerical-study', numerical_task=self.root/'size-input')
        session = self.worker.numerical_session
        coupling_name = next(iter(session.document['instance']['parameters']))
        saved_requests = []

        def measurement(size, *, reverse=False, periodic=True, coupling=1):
            count = 2*size
            plan = self.call('create_experiment', shape=[size, 1], periodic=[periodic, True],
                parameters={coupling_name: coupling},
                reason='Two ferromagnetic ground states; a logical-gate integration control, not topological order.')
            run = self.call('run', experiment_id=plan['experiment_id'])
            self.assertEqual(run['status'], 'computed')
            mes = self.call('measure', experiment_id=plan['experiment_id'], kind='mes', qs=[2], regions=[[0]],
                boundary_cycle=[1, 0], mes_options={'starts': 16, 'seed': 103, 'tolerance': 1e-8},
                memory_bytes=2**29, reason='Actual MES optimization of the two-state ferromagnetic control.')
            value = json.loads(session.resources[mes['resource']])['result']
            self.assertTrue(value['bases'])
            coefficients = obs.matrix_from_record(value['bases'][0]['coefficients'])
            with np.load(session.root/run['arrays']['resource']) as data:
                # Independent physical Z label: first/last coordinates are
                # the all-up/all-down product states at every size.
                physical = data['states'][[0, -1], :2] @ coefficients
            labels = np.argmax(np.abs(physical)**2, axis=0).tolist()
            self.assertEqual(sorted(labels), [0, 1])
            order = np.argsort(labels).tolist()
            if reverse:
                order.reverse()
            # Literal logical action in the full Hilbert space. Its physical
            # matrix is independent of the measured MES labels and phases.
            gate = np.eye(2**count, dtype=np.complex128)
            gate[np.ix_([0, 2**count-1], [0, 2**count-1])] = (
                np.diag([1., 1j]) @ np.array([[1., 1.], [1., -1.]])/np.sqrt(2))
            action = [{'factor_indices': list(range(count)), 'matrix': obs.matrix_record(gate)}]
            args = dict(kind='mapping_class', mes_bases=[{'measurement': mes['resource'], 'basis_index': 0,
                'column_order': order}], action=action, generator_product='U*S^-1', mapping_class='Logical phase times Hadamard',
                cycle_action=[[1, -1], [1, 0]], framing='Declared algebraic control, not a physical modular realization.',
                memory_bytes=2**29, reason='Measure the explicit full-space gate; keep physical interpretation separate.')
            saved_requests.append(args)
            ref = self.call('measure', **args)
            self.assertEqual(ref['status'], 'computed', json.loads(session.resources[ref['resource']]).get('reason'))
            return ref['resource']

        measured = [measurement(2), measurement(3, reverse=True), measurement(4)]
        samples = [{'measurement': measured[0]},
                   {'measurement': measured[1], 'column_order': [1, 0]},
                   {'measurement': measured[2], 'column_order': [0, 1]}]
        options = dict(quantity='relative_twists', comparison='size', samples=samples, tolerance=1e-6,
            sector_sequence='Full spin space at each length; columns matched by the independent local Z expectation.',
            correspondence='Match all-up and all-down rays across lengths; identical gate word, oriented cycle and cut.',
            reason='Developer cross-size comparison control; no TQFT interpretation.')
        with patch.object(dense, 'solve', side_effect=AssertionError('No new solves during size analysis')), \
             patch.object(topo, 'compare_action_frames', side_effect=AssertionError('Different Hilbert spaces have no ket overlap')):
            ref = self.call('compare_measurements', **options)
        result = json.loads(session.resources[ref['resource']])['result']
        self.assertTrue(result['within_tolerance'])
        self.assertIsNone(result['thermodynamic_twists'])
        self.assertEqual(len(result['comparisons_to_first']), 2)
        geometry = result['geometry']
        self.assertEqual([p['shape'] for p in geometry['points']], [[2, 1], [3, 1], [4, 1]])
        self.assertEqual(geometry['fixed_transverse_extent_families'][0]['fixed_extents'], [{'axis': 1, 'cells': 1}])
        self.assertTrue(all(len(f['computed_scales']) == 1 for f in geometry['uniform_growth_families']))
        for pair in result['comparisons_to_first']:
            self.assertIsNone(pair['frame_comparison'])
            self.assertEqual(len(pair['vacuum_comparisons']), 2)
            np.testing.assert_allclose(obs.matrix_from_record(
                pair['vacuum_comparisons'][0]['reference_relative_twists'])[:, 0], [1, 1j], atol=1e-6)
        with patch.object(np, 'load', side_effect=AssertionError('No state load for retained complex S comparison')):
            ref = self.call('compare_measurements', **{**options, 'quantity': 'modular_s'})
        s_result = json.loads(session.resources[ref['resource']])['result']
        self.assertTrue(s_result['within_tolerance'])
        self.assertIsNone(s_result['thermodynamic_S'])
        self.assertEqual(s_result['geometry'], geometry)
        for pair in s_result['comparisons_to_first']:
            self.assertEqual(len(pair['vacuum_comparisons']), 2)
            np.testing.assert_allclose(obs.matrix_from_record(pair['vacuum_comparisons'][0]['reference_S']),
                                       np.array([[1., 1.], [1., -1.]])/np.sqrt(2), atol=1e-6)
        with self.assertRaisesRegex(WorkerRefused, 'same physical instance'):
            self.call('compare_measurements', **{**options, 'quantity': 'modular_s', 'comparison': 'refinement'})
        wrong = deepcopy(options)
        wrong['samples'][1]['column_order'] = [0, 1]
        bad = self.call('compare_measurements', **wrong)
        self.assertFalse(json.loads(session.resources[bad['resource']])['result']['within_tolerance'])
        for change in ({'overlaps': [measured[0]]}, {'sector_sequence': ''},
                       {'samples': [{'measurement': v} for v in measured]},
                       {'samples': [samples[0], {'measurement': measured[1], 'column_order': [0]}]}):
            with self.assertRaises(WorkerRefused):
                self.call('compare_measurements', **{**options, **change})
        changed = self.call('measure', **{**saved_requests[1], 'cycle_action': [[0, -1], [1, 1]]})
        with self.assertRaisesRegex(WorkerRefused, 'directions'):
            self.call('compare_measurements', **{**options, 'samples': [
                samples[0], {'measurement': changed['resource'], 'column_order': [1, 0]}]})
        with self.assertRaisesRegex(WorkerRefused, 'torus boundary cycle'):
            measurement(2, periodic=False)
        altered = measurement(2, coupling=2)
        with self.assertRaisesRegex(WorkerRefused, 'boundary family'):
            self.call('compare_measurements', **{**options, 'samples': [
                samples[0], {'measurement': altered, 'column_order': [0, 1]}]})
        self.call('analyze', observations='Retained positive and wrong-correspondence finite comparisons.',
            limitations='Ferromagnetic logical control, not intrinsic order or a bulk spin determination.',
            next_questions='Use independently justified sector correspondence in physical studies.')
        self.worker.checkpoint()
        with patch.object(topo, 'compare_relative_twists', side_effect=AssertionError('Reopening must not recompute')), \
             patch.object(topo, 'compare_generator_s', side_effect=AssertionError('Reopening must not recompute S')):
            original = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'size-history', policy,
            history=blind_history(original, session.document))
        self.worker = Worker(self.root/'size-history-run', 'numerical-study', numerical_task=self.root/'size-history')
        historical = deepcopy(options)
        for sample in historical['samples']:
            sample['measurement'] = 'history/s0001/'+sample['measurement']
        with patch.object(np, 'load', side_effect=AssertionError('Text-only analysis needs no state archive')):
            ref = self.call('compare_measurements', **historical)
            s_ref = self.call('compare_measurements', **{**historical, 'quantity': 'modular_s'})
        self.assertEqual(json.loads(self.worker.numerical_session.resources[ref['resource']])['result'], result)
        self.assertEqual(json.loads(self.worker.numerical_session.resources[s_ref['resource']])['result'], s_result)
        self.call('analyze', observations='Same comparison from original text-only history.', limitations='Same finite scope.',
                  next_questions='No repeated numerical work.')
        self.worker.checkpoint()
        reopen_numerical(self.worker.run_root, session.document)

    def test_cross_size_mes_overlaps_reuse_cut_bindings_without_loading_states(self):
        from autotqft.realization import topological_observables as topo
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        session = self.worker.numerical_session
        measurements = {2: [], 3: []}
        for length in (2, 3):
            experiment = self.call('create_experiment', shape=[length, 1], periodic=[True, True])
            self.assertEqual(self.call('run', experiment_id=experiment['experiment_id'])['status'], 'computed')
            cuts = []
            for region, cycle in (([0], [1, 0]), ([1], [0, 1]), ([0, 1], [1, 1])):
                mes = self.call('measure', experiment_id=experiment['experiment_id'], kind='mes', qs=[1],
                    regions=[region], boundary_cycle=cycle, mes_options={'starts': 2, 'seed': 49},
                    reason='One-ray finite public-interface control, not a TQFT manifold.')
                cuts.append({'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0]})
            for number in (2, 3):
                measured = self.call('measure', kind='modular_s', mes_bases=cuts[:number],
                    reason='Retain the chosen physical cut coordinates and original precision.')
                measurements[number].append(measured['resource'])
        requests, outputs = [], []
        for number, sources in measurements.items():
            options = dict(quantity='modular_s', comparison='size', tolerance=1e-8,
                samples=[{'measurement': sources[0]}, {'measurement': sources[1],
                    'basis_column_orders': [[0]]*number}],
                correspondence='Declared corresponding cut columns at two lengths; no anyon identification.',
                reason='Exercise retained overlap comparison and historical receiving.')
            with patch.object(np, 'load', side_effect=AssertionError('No state load for retained overlaps')), \
                 patch.object(topo, 'mes', side_effect=AssertionError('No new MES optimization')):
                ref = self.call('compare_measurements', **options)
            value = json.loads(session.resources[ref['resource']])
            self.assertTrue(value['result']['within_tolerance'])
            self.assertIsNone(value['result']['thermodynamic_S'])
            self.assertEqual(value['result']['comparisons_to_first'][0]['compared_quantity'],
                             'phase_fixed_two_cut_overlap' if number == 2 else 'three_cut_S')
            self.assertEqual(len(value['source_context']['frames'][0]['mes_bases']), number)
            self.assertEqual(len(value['result']['geometry']['points']), 2)
            requests.append(options)
            outputs.append(value['result'])
        with self.assertRaisesRegex(WorkerRefused, 'column_order'):
            self.call('compare_measurements', **{**requests[0], 'samples': [requests[0]['samples'][0],
                {'measurement': measurements[2][1], 'column_order': [0]}]})
        with self.assertRaisesRegex(WorkerRefused, 'directions'):
            self.call('compare_measurements', **{**requests[0], 'samples': [requests[0]['samples'][0],
                {'measurement': measurements[3][1], 'basis_column_orders': [[0]]*3}]})
        self.call('analyze', observations='Finite cut-overlap comparisons retained.',
            limitations='One-ray calculation, not intrinsic topological order.', next_questions='Physical applicability remains separate.')
        self.worker.checkpoint()
        with patch.object(topo, 'compare_mes_overlaps', side_effect=AssertionError('Reopening does not recompute')):
            original = reopen_numerical(self.worker.run_root, session.document)
        from autotqft.realization.research_report import numerical_report
        report = numerical_report(self.worker.run_root, base=self.root)
        self.assertIn('complex two-cut overlap (S unresolved)', report)
        self.assertIn('conditional complex three-cut S', report)
        numerical.prepare_task(self.source, self.root/'cut-history-input', POLICY,
                               history=blind_history(original, session.document))
        self.worker = Worker(self.root/'cut-history', 'numerical-study', numerical_task=self.root/'cut-history-input')
        for request, expected in zip(requests, outputs):
            historical = deepcopy(request)
            for sample in historical['samples']:
                sample['measurement'] = 'history/s0001/'+sample['measurement']
            with patch.object(np, 'load', side_effect=AssertionError('History contains only original text')):
                measured = self.call('compare_measurements', **historical)
            self.assertEqual(json.loads(self.worker.numerical_session.resources[measured['resource']])['result'], expected)
        self.call('analyze', observations='Original cut comparisons reproduced from text.',
            limitations='Same finite scope.', next_questions='None for this interface control.')
        self.worker.checkpoint()
        reopen_numerical(self.worker.run_root, session.document)

    def test_cut_refinement_keeps_ambiguous_physical_rays_unresolved(self):
        from types import SimpleNamespace
        from autotqft.realization import topological_observables as topo
        # An equal-overlap rotation has two equally good physical assignments.
        # Even if a chosen matrix ordering happened to agree, it cannot certify
        # the requested correspondence. Public evidence reading is tested below.
        identity = np.eye(2, dtype=np.complex128)
        rotated = np.array([[1, 1], [1, -1]], dtype=np.complex128)/np.sqrt(2)
        other_cuts = [np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]],
                              dtype=np.complex128) for theta in (.31, .62)]
        cycles = [[1, 0], [0, 1], [1, 1]]
        for count in (2, 3):
            frames = []
            for first in (identity, rotated):
                coefficients = [first]+other_cuts[:count-1]
                evaluator = topo.modular_s_two_bases if count == 2 else topo.modular_s_three_bases
                value = evaluator(coefficients, cycles[:count])
                frames.append({'mes_bases': [], 'coefficients': coefficients, 'keys': [0, 1],
                    'projection': value, 'value': {'request': {}, 'result': value}})
            entries = {(i, j): identity[i, j] for i in range(2) for j in range(2)}
            saved = []
            def store(name, raw):
                saved.append(json.loads(raw))
                return {'resource': name, **numerical.binding(raw)}
            session = SimpleNamespace(ledger={'input_bindings': {}}, store=store)
            with patch.object(numerical, '_action_comparison_evidence', return_value=(frames, entries, {}, [])), \
                 patch.object(topo, 'compare_mes_overlaps', side_effect=AssertionError('Do not compare an arbitrary tied assignment')):
                ref = numerical._compare_actions({'quantity': 'modular_s', 'comparison': 'refinement',
                    'correspondence': 'Known equal physical overlaps, no preferred labels.'}, session, {}, None)
            self.assertEqual(ref['status'], 'unresolved_mes_ray_matching')
            result = saved[0]['result']
            self.assertIsNone(result['within_tolerance'])
            self.assertIsNone(result['max_entry_error'])
            self.assertIsNone(result['thermodynamic_S'])
            self.assertEqual(result['frame_comparisons'][0]['status'], 'ambiguous_ray_matching')
            self.assertEqual(result['compared_quantity'], 'phase_fixed_two_cut_overlap' if count == 2 else 'three_cut_S')

    def test_cut_refinement_uses_retained_physical_rays_and_reopens_from_text(self):
        from autotqft.realization import topological_observables as topo
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        from autotqft.realization.research_report import numerical_report
        session = self.worker.numerical_session
        experiment = self.call('create_experiment', shape=[2, 1], periodic=[True, True])
        self.assertEqual(self.call('run', experiment_id=experiment['experiment_id'])['status'], 'computed')
        cuts = []
        for region, cycle in (([0], [1, 0]), ([1], [0, 1]), ([0, 1], [1, 1])):
            mes = self.call('measure', experiment_id=experiment['experiment_id'], kind='mes', qs=[2],
                state_coefficients={'real': [[np.sqrt(.3)], [0.]], 'imaginary': [[0.], [np.sqrt(.7)]]},
                regions=[region], boundary_cycle=cycle, mes_options={'starts': 2, 'seed': 57},
                reason='One-ray actual ED composition control, not topological order.')
            gram = json.loads(session.resources[mes['resource']])['result']['candidate_gram_matrix']
            self.assertEqual(np.shape(gram['real']), (2, 2))
            cuts.append({'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0]})
        source_gram = self.call('measure', experiment_id=experiment['experiment_id'], kind='mapping_class', qs=[2],
            action=[{'factor_permutation': [0, 1, 2, 3]}], mapping_class='identity',
            cycle_action=[[1, 0], [0, 1]], framing='Identity source-metric control.',
            reason='A retained physical-action source Gram can also supply original overlaps.')
        requests, results = [], []
        for count in (2, 3):
            original = self.call('measure', kind='modular_s', mes_bases=cuts[:count], reason='Original cut overlaps.')
            repeated = self.call('measure', kind='modular_s', mes_bases=cuts[:count], reason='Same physical rays retained separately.')
            options = dict(quantity='modular_s', comparison='refinement', tolerance=1e-10,
                samples=[{'measurement': original['resource']}, {'measurement': repeated['resource']}],
                correspondence='Same-geometry physical rays; derive their correspondence from retained overlaps.',
                overlaps=[source_gram['resource']],
                reason='No manual anyon assignment or repeated state loading.')
            with patch.object(np, 'load', side_effect=AssertionError('No states loaded for refinement')), \
                 patch.object(topo, 'mes', side_effect=AssertionError('No MES search during comparison')):
                ref = self.call('compare_measurements', **options)
            value = json.loads(session.resources[ref['resource']])['result']
            self.assertTrue(value['within_tolerance'])
            self.assertEqual(len(value['frame_comparisons']), count)
            self.assertTrue(all(row['status'] == 'aligned' for row in value['frame_comparisons']))
            self.assertEqual(value['compared_quantity'], 'phase_fixed_two_cut_overlap' if count == 2 else 'three_cut_S')
            self.assertIsNone(value['thermodynamic_S'])
            requests.append(options); results.append(value)
        changed_cut = self.call('measure', experiment_id=experiment['experiment_id'], kind='mes', qs=[2],
            state_coefficients={'real': [[np.sqrt(.3)], [0.]], 'imaginary': [[0.], [np.sqrt(.7)]]},
            regions=[[2]], boundary_cycle=[1, 0], mes_options={'starts': 2, 'seed': 57},
            reason='A different physical cut cannot masquerade as numerical refinement.')
        changed = self.call('measure', kind='modular_s',
            mes_bases=[{**cuts[0], 'measurement': changed_cut['resource']}, cuts[1]],
            reason='Retain the changed region explicitly.')
        with self.assertRaisesRegex(WorkerRefused, 'MES cut'):
            self.call('compare_measurements', **{**requests[0], 'samples': [requests[0]['samples'][0],
                {'measurement': changed['resource']}]})
        self.call('analyze', observations='Retained cut refinement is qualified at its finite scope.',
            limitations='One-state control, not a phase or error certificate.', next_questions='None for this interface control.')
        self.worker.checkpoint()
        with patch.object(topo, 'compare_mes_overlaps', side_effect=AssertionError('Reopening is not recomputation')):
            original = reopen_numerical(self.worker.run_root, session.document)
        report = numerical_report(self.worker.run_root, base=self.root)
        self.assertIn('complex two-cut overlap (S unresolved)', report)
        self.assertIn('conditional complex three-cut S', report)
        numerical.prepare_task(self.source, self.root/'refinement-history-input', POLICY,
            history=blind_history(original, session.document))
        self.worker = Worker(self.root/'refinement-history', 'numerical-study', numerical_task=self.root/'refinement-history-input')
        for request, expected in zip(requests, results):
            request = deepcopy(request)
            for sample in request['samples']:
                sample['measurement'] = 'history/s0001/'+sample['measurement']
            request['overlaps'] = ['history/s0001/'+r for r in request['overlaps']]
            with patch.object(np, 'load', side_effect=AssertionError('Text history carries no arrays')):
                ref = self.call('compare_measurements', **request)
            self.assertEqual(json.loads(self.worker.numerical_session.resources[ref['resource']])['result'], expected)
        self.call('analyze', observations='Same finite comparison from retained text.', limitations='Same scope.', next_questions='None.')
        self.worker.checkpoint()
        reopen_numerical(self.worker.run_root, session.document)

    def test_progress_keeps_numerical_residuals_and_subspace_counts_without_private_context(self):
        event = {'phase': 'block_ritz_iteration', 'iteration': 2,
                 'relative_residuals': [1e-3, 1e-8], 'candidates': [2, 5], 'stable_candidates': [2],
                 'passed': False, 'detail': 'PRIVATE_NATIVE_CONTEXT'}
        self.assertEqual(numerical.progress_event(event), {k: v for k, v in event.items() if k != 'detail'})
        invalid = numerical.progress_event({'phase': 'native_solver_progress',
            'candidate_energy': float('nan'), 'candidate_residual_norm': -1., 'kernel': 'PRIVATE_NATIVE_CONTEXT'})
        self.assertNotIn('candidate_energy', invalid)
        self.assertEqual(invalid['invalid_numeric_fields'], ['candidate_energy', 'candidate_residual_norm'])
        self.assertEqual(numerical.progress_event(invalid), invalid)
        rounded = {'phase': 'mes_search_return', 'renyi2_nats': -2.22e-16}
        self.assertEqual(numerical.progress_event(rounded), rounded)
        seed = {'phase': 'complement_search_start', 'seed': [912051, 4411463, 14]}
        self.assertEqual(numerical.progress_event(seed), seed)

    def test_persistence_progress_reaches_the_public_stream_without_private_context(self):
        stream = io.StringIO()
        events = [{'phase': 'mps_persist_start'},
                  {'phase': 'mps_persist_return', 'byte_count': 1048576, 'elapsed_seconds': .25},
                  {'phase': 'mps_persist_failure', 'elapsed_seconds': .5},
                  {'phase': 'operator_compile_terms', 'completed': 12, 'total': 30, 'tensor_terms': 11},
                  {'phase': 'mpo_terms_start', 'total': 11},
                  {'phase': 'mpo_terms_return', 'tensor_terms': 11, 'local_operators': 7},
                  {'phase': 'mpo_graph_start', 'tensor_terms': 11, 'local_operators': 7},
                  {'phase': 'mpo_graph_return', 'maximum_bond': 4, 'grid_entries': 16,
                   'estimated_peak_bytes': 1048576, 'allocation_bytes': 2097152},
                  {'phase': 'mpo_build_start', 'maximum_bond': 4},
                  {'phase': 'mpo_build_return', 'maximum_bond': 4, 'elapsed_seconds': .25},
                  {'phase': 'mes_refinement_start', 'completed': 0, 'total': 2},
                  {'phase': 'mes_refinement_progress', 'function_evaluations': 7, 'gradient_norm': 1e-9},
                  {'phase': 'mes_refinement_failure', 'function_evaluations': 8},
                  {'phase': 'mes_refinement_return', 'function_evaluations': 8, 'passed': False}]
        with patch('sys.stdout', stream):
            for event in events:
                numerical.numerical_progress('p0001', {**event, 'path': 'PRIVATE_NATIVE_PATH'})
        records = [json.loads(line.removeprefix('numerical-progress '))
                   for line in stream.getvalue().splitlines()]
        self.assertEqual(records, [{'experiment_id': 'p0001', **event} for event in events])
        for event in events:
            self.assertEqual(numerical.progress_event(event), event)
        invalid = numerical.progress_event({'phase': 'mps_persist_return', 'byte_count': float('nan')})
        self.assertEqual(invalid['invalid_numeric_fields'], ['byte_count'])
        self.assertNotIn('byte_count', invalid)
        self.assertEqual(numerical.progress_event(invalid), invalid)

    def test_majorana_progress_preserves_counts_without_native_context(self):
        for phase in ("majorana_count_start", "majorana_count_sectors", "majorana_count_return", "majorana_count_failure"):
            result = numerical.progress_event({"phase": phase, "total": 32, "completed": 16,
                "single_particle_dimension": 8, "elapsed_seconds": .25, "detail": "PRIVATE_NATIVE_CONTEXT"})
            self.assertEqual(result["phase"], phase)
            self.assertEqual((result["completed"], result["total"]), (16, 32))
            self.assertEqual(result["single_particle_dimension"], 8)
            self.assertNotIn("detail", result)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "private-model.json"
        self.document = load(EXAMPLES / "binary-cell.json")
        self.document["id"] = "RESTRICTED_TARGET_CANARY"
        self.document["source_map"] = {"private_path": "RESTRICTED_SOURCE_CANARY"}
        self.source.write_bytes(numerical.encoded(self.document))
        numerical.prepare_task(self.source, self.root / "input", POLICY)
        self.worker = Worker(self.root / "run", "numerical-study", numerical_task=self.root / "input")

    def call(self, verb, **params):
        return self.worker.dispatch("numerical-study." + verb, params)

    def test_experiment_surface_preserves_physical_parameter_and_archive_names(self):
        # Names inside the Hamiltonian are scientific data, not API fields.
        opaque = {'instance': {'parameters': {'plan': 2}},
                  'parameters': {'candidate_plans': 3}, 'text': '{"plan":"original"}'}
        self.assertEqual(numerical.experiment_fields(opaque), opaque)
        parameters = deepcopy(self.worker.numerical_session.document['instance']['parameters'])
        selected = self.call('create_experiment', shape=[1, 1], parameters=parameters)
        self.assertEqual(selected['instance']['parameters'], parameters)
        self.assertNotIn('plan', selected)
        key = selected['experiment_id']
        self.assertIn('create_experiment', self.call('guide')['operations'])
        self.assertEqual(self.call('guide')['pending_experiment_ids'], [key])
        with self.assertRaises(WorkerRefused):
            self.call('plan', shape=[1, 1])
        with self.assertRaises(WorkerRefused):
            self.call('run', plan=key)
        result = self.call('run', experiment_id=key)
        self.assertEqual(result['status'], 'computed')
        original = json.loads(self.worker.numerical_session.resources[result['resource']])
        self.assertEqual(original['plan'], key)
        self.assertEqual(self.call('read', resource=result['resource'])['text'],
                         self.worker.numerical_session.resources[result['resource']].decode())

    def test_method_help_is_paginated_read_only_and_not_scientific_evidence(self):
        session = self.worker.numerical_session
        ledger, resources = deepcopy(session.ledger), dict(session.resources)
        topics = self.call('describe')['help_topics']
        self.assertEqual(self.call('guide')['help_topics'], topics)
        for topic in topics:
            pages, offset = [], 0
            while True:
                page = self.call('guide', topic=topic, characters=1200, offset=offset)
                pages.append(page['text'])
                if page['next_offset'] is None:
                    break
                self.assertGreater(page['next_offset'], offset)
                offset = page['next_offset']
            expected = (Path(numerical.__file__).resolve().parents[3] /
                        '.agents/skills/program-numerical-study/references' / (topic+'.md')).read_text()
            self.assertEqual(''.join(pages), expected)
        with self.assertRaises(WorkerRefused):
            self.call('guide', topic='../SKILL')
        with self.assertRaisesRegex(WorkerRefused, 'Select a guide topic'):
            self.call('guide', offset=1)
        self.assertEqual(session.ledger, ledger)
        self.assertEqual(session.resources, resources)
        # Help remains available for a later operation; it is not a source
        # artifact that must be exported or bound into the physical assessment.
        p = self.call('create_experiment')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        self.assertTrue(self.call('guide', topic='observables')['text'])
        self.assertEqual(self.call('measure', experiment_id=p, kind='entanglement',
                        qs=[1], regions=[[0]], reason='Use retained states after method help.')['status'], 'computed')

    def test_estimates_do_not_refuse_dense_states_or_lightweight_measurements(self):
        session = self.worker.numerical_session
        values = []
        for hint in (1, 2**30):
            experiment_id = self.call('create_experiment', memory_bytes=hint, reason='The same finite scientific request.')
            self.assertEqual(experiment_id['availability'], 'ready')
            self.assertEqual(experiment_id['method'], 'complete_dense_reference')
            result = self.call('run', experiment_id=experiment_id['experiment_id'])
            self.assertEqual(result['status'], 'computed')
            values.append(json.loads(session.resources[session.runs[experiment_id['experiment_id']]['summary']['resource']])['energies'])
        np.testing.assert_array_equal(*values)
        retained = session.root/session.runs[experiment_id['experiment_id']]['arrays']['resource']
        original = retained.read_bytes()
        model = numerical.interpret(session.document)
        space = model.spaces[model.assignment[0]]
        number = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k), np.complex128), np.diag([0., 1.])))
        channels = [{'factor_index': i, 'operator': number} for i in (0, 1)]
        outputs = []
        with patch.object(dense, 'solve', side_effect=AssertionError('Reuse original states')):
            for supplied in ({}, {'memory_bytes': 1}):
                measured = self.call('measure', experiment_id=experiment_id['experiment_id'], kind='products', qs=[1],
                    correlation_operators=channels, reason='Measure a selected finite state.', **supplied)
                self.assertEqual(measured['status'], 'computed')
                report = self.call('analyze_correlations', measurement=measured['resource'],
                    operators=channels, state={'state_index': 1}, momenta=[[0, 0], [0.5, 0]],
                    reason='Use retained moments directly.', **supplied)
                outputs.append(json.loads(session.resources[report['resource']])['result'])
                estimate = measured['resource_estimate']
                combined = estimate['calculation']
                self.assertEqual(combined['estimated_peak_bytes'], max(estimate['estimated_peak_bytes'],
                    experiment_id['resource_estimate']['estimated_peak_bytes']))
                self.assertTrue(combined['source_estimates_complete'])
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(retained.read_bytes(), original)

    def test_retained_correlations_keep_selection_geometry_and_text_history(self):
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        from autotqft.realization import observables
        p = self.call('create_experiment', shape=[2, 1], reason='Small complete spectral reference for the correlation consumer.')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        from autotqft.lattice.model import interpret
        model = interpret(self.worker.numerical_session.document)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k), np.complex128), np.diag([0., 1.])))
        operators = [{'factor_index': i, 'operator': name} for i in range(4)]
        m = self.call('measure', experiment_id=p, kind='products', correlation_operators=operators, qs=[1, 2],
                      memory_bytes=2**28, reason='Complete selected-support moments, including onsite squares.')
        s = self.worker.numerical_session
        original = json.loads(s.resources[m['resource']])
        self.assertEqual(original['request']['products'], observables.correlation_products(operators))
        options = dict(measurement=m['resource'], operators=operators, state={'q': 2}, momenta=[[0., 0.], [.5, 0.]],
                       memory_bytes=2**28, reason='Finite structure factors with explicit projector and normalization.')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No saved-state loading')):
            ref = self.call('analyze_correlations', **options)
            result = json.loads(s.resources[ref['resource']])
            self.assertEqual(result['result']['status'], 'computed')
            self.assertEqual(result['result']['normalization'], 4)
            self.assertEqual(result['source_context']['spectral_evidence_reference'], original['spectral_evidence_reference'])
            underestimated = self.call('analyze_correlations', **{**options, 'memory_bytes': 1})
            self.assertEqual(underestimated['status'], 'computed')
            self.assertEqual(json.loads(s.resources[underestimated['resource']])['result'], result['result'])
            self.assertEqual(s.resources[m['resource']], numerical.encoded(original))
        self.call('analyze', observations='Finite raw and connected Fourier moments on the declared projector.',
                  limitations='No order or ground-space completeness inferred.', next_questions='Assess consequential geometry and channel choices.')
        self.worker.checkpoint()
        retained = reopen_numerical(self.worker.run_root, s.document)
        history = blind_history(retained, s.document)
        numerical.prepare_task(self.source, self.root/'correlation-input', {**POLICY, 'max_runs': 0}, history=history)
        worker = Worker(self.root/'correlation-run', 'numerical-study', numerical_task=self.root/'correlation-input')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('Text history cannot load a ket')):
            new = worker.dispatch('numerical-study.analyze_correlations',
                                  {**options, 'measurement': 'history/s0001/'+m['resource']})
            self.assertEqual(new['status'], 'computed')
            worker.dispatch('numerical-study.analyze', {'observations': 'Reused the original finite moments.',
                'limitations': 'No independent repeat.', 'next_questions': 'Keep ground-state and geometric obligations.'})
            worker.checkpoint()
            self.assertEqual(len(reopen_numerical(worker.run_root, s.document)['size_analyses']), 1)
            from autotqft.realization.research_report import numerical_report
            from urllib.parse import unquote
            import re
            report = numerical_report(worker.run_root, base=worker.run_root)
            self.assertIn('inputs/history.json', report)
            self.assertIn('history/s0001/', report)
            for target in re.findall(r'\]\(([^)]+)\)', report):
                self.assertTrue((worker.run_root/unquote(target)).is_file(), target)
            self.assertFalse((worker.run_root/'numerical/history/s0001'/m['resource']).exists())

    def test_correlation_output_estimate_accounts_for_momentum_grid_and_serialization(self):
        from autotqft.lattice.model import interpret
        from autotqft.realization import observables
        p = self.call('create_experiment', shape=[1, 1], reason='Small complete reference for output allocation.')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        model = interpret(self.worker.numerical_session.document)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k), np.complex128), np.diag([0., 1.])))
        operators = [{'factor_index': 0, 'operator': name}]
        source = self.call('measure', experiment_id=p, kind='products', correlation_operators=operators, qs=[1],
            memory_bytes=2**28, reason='One-site retained moments.')
        session = self.worker.numerical_session
        options = dict(measurement=source['resource'], operators=operators, state={'state_index': 1},
            momenta=[[0., 0.]], memory_bytes=2**21, reason='Count output storage before computing a grid.')
        small = self.call('analyze_correlations', **options)
        self.assertEqual(small['status'], 'computed')
        small_record = json.loads(session.resources[small['resource']])
        wide = self.call('analyze_correlations', **{**options, 'momenta': [[i/20000, 0.] for i in range(20000)]})
        self.assertEqual(wide['status'], 'computed')
        wide_record = json.loads(session.resources[wide['resource']])
        self.assertEqual(len(wide_record['result']['structure_factors']), 20000)
        self.assertGreater(wide_record['resource_estimate']['estimated_peak_bytes'], options['memory_bytes'])
        self.assertGreater(wide_record['resource_estimate']['output_storage_bytes_upper'],
                           10000*small_record['resource_estimate']['output_storage_bytes_upper'])
        accepted = self.call('analyze_correlations', **{**options, 'memory_bytes': 2**26,
            'momenta': [[i/1024, 0.] for i in range(1024)]})
        self.assertEqual(accepted['status'], 'computed')
        data = session.resources[accepted['resource']]
        record = json.loads(data)
        self.assertEqual(len(record['result']['structure_factors']), 1024)
        self.assertGreater(record['resource_estimate']['estimated_peak_bytes'], len(data))

    def test_correlation_estimate_includes_large_decoded_source(self):
        import tracemalloc
        from autotqft.lattice.model import interpret
        session = self.worker.numerical_session
        experiment_id = self.call('create_experiment', shape=[2, 2])['experiment_id']
        self.assertEqual(self.call('run', experiment_id=experiment_id)['status'], 'computed')
        model = interpret(session.document)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k)), np.diag([0, 1])))
        operators = [{'factor_index': 0, 'operator': name}]
        measured = self.call('measure', experiment_id=experiment_id, kind='products', qs=[256],
            correlation_operators=operators, memory_bytes=2**30,
            reason='Two actual projected products over a complete 256-column ED frame.')
        self.assertEqual(measured['status'], 'computed')
        params = dict(measurement=measured['resource'], operators=operators, state={'q': 256},
            momenta=[[0., 0.]], memory_bytes=10*2**20,
            reason='Estimate decoded records as well as the small scalar result.')
        estimated = []
        estimate_record, make_reader = numerical._correlation_record_memory, numerical.evidence_reader
        def estimate_before_read(session, reference):
            estimated.append(reference)
            return estimate_record(session, reference)
        def reader_after_estimate(session):
            read_record = make_reader(session)
            def read(reference):
                self.assertTrue(estimated)
                self.assertEqual(estimated[-1], reference)
                return read_record(reference)
            return read
        with patch.object(numerical, '_correlation_record_memory', side_effect=estimate_before_read), \
             patch.object(numerical, 'evidence_reader', side_effect=reader_after_estimate):
            tracemalloc.start()
            try:
                ref = self.call('analyze_correlations', **params)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
        record = json.loads(session.resources[ref['resource']])
        self.assertEqual(ref['status'], 'computed')
        self.assertGreater(record['resource_estimate']['estimated_peak_bytes'], peak)
        self.assertAlmostEqual(record['result']['structure_factors'][0]['raw'], .5)
        self.assertAlmostEqual(record['result']['structure_factors'][0]['connected'], .25)
        self.assertGreater(record['resource_estimate']['source_storage_bytes_upper'],
                           record['resource_estimate']['serialized_source_bytes'])
        self.assertNotIn('allocated_bytes', record['resource_estimate'])
        revised = self.call('analyze_correlations', **{**params, 'memory_bytes': 1})
        self.assertEqual(revised['status'], 'computed')
        self.assertEqual(json.loads(session.resources[revised['resource']])['result'], record['result'])
        self.assertFalse(session.frozen)

        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        self.call('analyze', observations='Complete-frame onsite sum rule.',
                  limitations='Consumer correctness, not a ground-state study.', next_questions='None in this regression.')
        self.worker.checkpoint()
        original = dict(session.resources)
        reopened = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'source-estimate-history',
            {**POLICY, 'max_runs': 0}, history=blind_history(reopened, session.document))
        later = Worker(self.root/'source-estimate-later', 'numerical-study',
                       numerical_task=self.root/'source-estimate-history')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state loading')):
            # No caller memory estimate is necessary for an analysis request.
            replay = later.dispatch('numerical-study.analyze_correlations',
                {**{k: v for k, v in params.items() if k != 'memory_bytes'},
                 'measurement': 'history/s0001/'+measured['resource']})
        self.assertEqual(replay['status'], 'computed')
        data = json.loads(later.numerical_session.resources[replay['resource']])
        self.assertEqual(data['result'], record['result'])
        self.assertIsNone(data['resource_estimate']['initial_estimate_bytes'])
        later.dispatch('numerical-study.analyze', {'observations': 'Same retained moments.',
            'limitations': 'No new solve.', 'next_questions': 'None in this regression.'})
        later.checkpoint()
        reopen_numerical(later.run_root, session.document)
        self.assertEqual(session.resources, original)

    def test_correlation_methods_follow_frames_and_preserve_completed_views(self):
        self.native_control('_correlation_method_control')

    def _correlation_method_control(self):
        from autotqft.lattice.model import interpret
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        experiment_ids, union, count, indices = self.mixed_method_union()
        session = self.worker.numerical_session
        model = interpret(session.document)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k)), np.diag([0, 1])))
        operators = [{'factor_index': i, 'operator': name} for i in (0, 7)]
        args = dict(kind='products', sector_analysis=union['resource'], qs=[count],
            correlation_operators=operators, memory_bytes=2**30, reason='Mixed-method original frame.')
        measured = self.call('measure', **args)
        options = dict(measurement=measured['resource'], operators=operators,
            momenta=[[0.]], memory_bytes=2**30, reason='Methods stay with each bound source frame.')
        for state in ({'q': count}, {'state_index': indices[1]}):
            ref = self.call('analyze_correlations', state=state, **options)
            payload = json.loads(session.resources[ref['resource']])
            context = payload['source_context']
            self.assertNotIn('method', context)
            self.assertEqual([(s['plan'], s['method']) for s in context['source_frames']],
                             [(p['experiment_id'], p['method']) for p in experiment_ids])
        column = context['frame_columns'][indices[1]-1]
        self.assertEqual(column['source_run']['resource'], session.runs[experiment_ids[1]['experiment_id']]['resource'])
        legacy = deepcopy(payload)
        legacy['source_context']['method'] = experiment_ids[0]['method']
        for source in legacy['source_context']['source_frames']:
            source.pop('method')
        old = session.store('size-analyses/f0003.json', numerical.encoded(legacy))
        session.ledger['size_analyses'].append(old)
        for original, field in ((payload, 'source'), (legacy, 'common')):
            changed = deepcopy(original)
            if field == 'source':
                changed['source_context']['source_frames'][1]['method'] = experiment_ids[0]['method']
            else:
                changed['source_context']['method'] = experiment_ids[1]['method']
            binding = {'resource': 'size-analyses/f0001.json', **numerical.binding(numerical.encoded(changed))}
            ledger = deepcopy(session.ledger); ledger['size_analyses'] = [binding]
            with self.assertRaisesRegex(ValueError, 'original physical/state context'):
                numerical.read_derived(None, ledger,
                    lambda r: changed if r == binding else json.loads(session.resources[r['resource']]),
                    ledger['input_bindings'])
        coefficients = np.zeros((count, 1), np.complex128)
        coefficients[np.asarray(indices)-1, 0] = [1/np.sqrt(2), 1j/np.sqrt(2)]
        transformed = self.call('measure', **args, state_coefficients=obs.matrix_record(coefficients))
        superposition = self.call('analyze_correlations', **{**options,
            'measurement': transformed['resource'], 'state': {'state_index': 1}})
        transformed_context = json.loads(session.resources[superposition['resource']])['source_context']
        self.assertEqual({s['method'] for s in transformed_context['source_frames']}, {p['method'] for p in experiment_ids})
        self.assertEqual(obs.matrix_from_record(transformed_context['state_selection']['coefficients']).tolist(), coefficients.tolist())
        self.call('analyze', observations='Each original frame retains its own ED method.',
                  limitations='Selected moments do not establish a phase.', next_questions='None in this regression.')
        self.worker.checkpoint()
        originals = dict(session.resources)
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No ket load for historical moments')), \
             patch.object(dense, 'solve', side_effect=AssertionError('No historical solve')):
            reopened = reopen_numerical(self.worker.run_root, session.document)
            numerical.prepare_task(self.source, self.root/'correlation-method-history-input',
                {**POLICY, 'max_runs': 0, 'memory_bytes': 2**30}, history=blind_history(reopened, session.document))
            self.worker = Worker(self.root/'correlation-method-history-run', 'numerical-study',
                                 numerical_task=self.root/'correlation-method-history-input')
            new = self.call('analyze_correlations', **{**options,
                'measurement': 'history/s0001/'+measured['resource'], 'state': {'state_index': indices[1]}})
            fresh = json.loads(self.worker.numerical_session.resources[new['resource']])['source_context']
            self.assertNotIn('method', fresh)
            self.assertEqual([(s['plan'], s['method']) for s in fresh['source_frames']],
                             [('history/s0001/'+p['experiment_id'], p['method']) for p in experiment_ids])
            self.call('analyze', observations='Completed mixed-method moments reused with their original sources.',
                      limitations='No independent repeat.', next_questions='None in this regression.')
            self.worker.checkpoint()
            reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(session.resources, originals)

    def test_correlations_bind_union_columns_and_each_source_quality(self):
        from autotqft.lattice.model import interpret
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        numerical.prepare_task(self.source, self.root/'correlation-union-input', {**POLICY, 'memory_bytes': 2**30})
        self.worker = Worker(self.root/'correlation-union-run', 'numerical-study', numerical_task=self.root/'correlation-union-input')
        s, experiment_ids = self.worker.numerical_session, []
        for momentum, tolerance in ((0, 1e-9), (1, 1e-11)):
            p = self.call('create_experiment', shape=[2, 1], quality_tolerance=tolerance,
                sector={'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}], 'label': [1],
                        'translation': {'axes': [0], 'momenta': [momentum]}})['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            experiment_ids.append(p)
        union = self.call('compare_sectors', experiment_ids=experiment_ids, charge_label=[1], qs=[4], memory_bytes=2**28,
                          reason='Complete momentum partition of the one-particle space.')
        model = interpret(s.document)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k)), np.diag([0, 1])))
        operators = [{'factor_index': i, 'operator': name} for i in range(4)]
        measured = self.call('measure', kind='products', sector_analysis=union['resource'], qs=[4],
            correlation_operators=operators, memory_bytes=2**28, reason='Literal full-support moments in the union.')
        args = dict(measurement=measured['resource'], operators=operators, state={'q': 4},
                    momenta=[[0., 0.]], memory_bytes=2**28, reason='Finite fixed-number sum rule.')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No loading to analyze saved moments')):
            result = self.call('analyze_correlations', **args)
            payload = json.loads(s.resources[result['resource']])
            context = payload['source_context']
            self.assertNotIn('source_run', context)
            self.assertNotIn('sector', context)
            self.assertEqual({row['quality']['tolerance'] for row in context['source_frames']}, {1e-9, 1e-11})
            self.assertEqual([row['plan'] for row in context['source_frames']], experiment_ids)
            levels = json.loads(s.resources[measured['resource']])['sector_levels']
            for column, level in zip(context['frame_columns'], levels):
                self.assertEqual(column['column'], level['sector_index'])
                self.assertEqual(column['source_run']['resource'], s.runs[level['source']]['resource'])
            self.assertAlmostEqual(payload['result']['structure_factors'][0]['raw'], .25, places=12)
            self.assertAlmostEqual(payload['result']['structure_factors'][0]['connected'], 0., places=12)
            altered = deepcopy(payload)
            altered['source_context']['source_frames'][0]['quality']['tolerance'] *= .1
            changed = {'resource': result['resource'], **numerical.binding(numerical.encoded(altered))}
            ledger = deepcopy(s.ledger); ledger['size_analyses'] = [changed]
            with self.assertRaisesRegex(ValueError, 'original physical/state context'):
                numerical.read_derived(None, ledger,
                    lambda r: altered if r == changed else json.loads(s.resources[r['resource']]),
                    ledger['input_bindings'])
            self.call('analyze', observations='Physical union coordinates and source precision are distinct.',
                limitations='Finite sum rule only.', next_questions='None for this control.')
            self.worker.checkpoint()
            reopened = reopen_numerical(self.worker.run_root, s.document)
        numerical.prepare_task(self.source, self.root/'correlation-union-history', {**POLICY, 'max_runs': 0},
                               history=blind_history(reopened, s.document))
        later = Worker(self.root/'correlation-union-later', 'numerical-study', numerical_task=self.root/'correlation-union-history')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No historical arrays supplied')):
            result = later.dispatch('numerical-study.analyze_correlations',
                                    {**args, 'measurement': 'history/s0001/'+measured['resource']})
            self.assertEqual(result['status'], 'computed')
            later.dispatch('numerical-study.analyze', {'observations': 'Original union moments reused.',
                'limitations': 'No new state computation.', 'next_questions': 'None for this control.'})
            later.checkpoint()
            reopen_numerical(later.run_root, s.document)

    def test_entropy_comparison_keeps_regions_failures_and_original_sources(self):
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        session = self.worker.numerical_session
        experiment_id = self.call('create_experiment', shape=[2, 1], reason='Small complete reference for retained entropy analysis.')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=experiment_id)['status'], 'computed')
        refs = [self.call('measure', experiment_id=experiment_id, kind='entanglement', qs=[1], regions=[[0], [0, 1]],
                         reason='Retain an available entropy request.')]
        with patch.object(numerical, '_measure_frame', side_effect=dense.ReferenceUnavailable('Unsupported contraction')):
            refs.append(self.call('measure', experiment_id=experiment_id, kind='entanglement', qs=[1], regions=[[0], [0, 1]],
                                  reason='Retain a method limitation without fabricating an entropy.'))
        samples = [{'measurement': refs[0]['resource'], 'state_index': 1, 'region_index': i} for i in (0, 1)]
        options = dict(quantity='entropy_nats', correspondence='Same saved pure column; explicitly different regions.',
                       tolerance=1e-8, reason='Finite region dependence, without a scaling fit.')
        originals = dict(session.resources)
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load')), \
             patch.object(dense, 'solve', side_effect=AssertionError('No solve')):
            ref = self.call('compare_measurements', samples=samples, comparison='region', **options)
            payload = json.loads(session.resources[ref['resource']])
            family, = payload['result']['families']
            self.assertEqual([p['regions'] for p in family['points']], [[[0]], [[0, 1]]])
            self.assertEqual(family['geometry']['points'][0]['computed_measurement'], True)
            self.assertNotIn('computed_spectrum', family['geometry']['points'][0])
            self.assertIsNone(payload['result']['thermodynamic_gamma'])
            with self.assertRaisesRegex(WorkerRefused, 'regions and sector'):
                self.call('compare_measurements', samples=samples, comparison='refinement', **options)
            failed = [samples[0], {**samples[0], 'measurement': refs[1]['resource']}]
            result = self.call('compare_measurements', samples=failed, comparison='refinement', **options)
            rows = json.loads(session.resources[result['resource']])['result']['families'][0]
            self.assertEqual(rows['points'][1]['status'], 'unavailable')
            self.assertIsNone(rows['within_tolerance'])
            self.assertFalse(rows['complete_selected_values'])
            with self.assertRaises(WorkerRefused):
                self.call('compare_measurements', samples=samples, comparison='region', **{**options, 'quantity': 'gamma_estimate_nats'})
        self.assertTrue(all(session.resources[k] == v for k, v in originals.items()))
        self.call('analyze', observations='Retained region data preserve the unavailable request.',
                  limitations='No thermodynamic entropy or numerical convergence certificate.', next_questions='Select useful physical regions.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        # Text-only history is enough. Two generations preserve the original
        # measurement/state association without copying or loading a ket.
        for generation in range(2):
            history = blind_history(reopened, session.document)
            numerical.prepare_task(self.source, self.root/f'entropy-input-{generation}', {**POLICY, 'max_runs': 0}, history=history)
            self.worker = Worker(self.root/f'entropy-run-{generation}', 'numerical-study',
                                 numerical_task=self.root/f'entropy-input-{generation}')
            samples = [{**s, 'measurement': 'history/s0001/'+s['measurement']} if generation == 0 else s for s in samples]
            with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No historical state load')):
                self.call('compare_measurements', samples=samples, comparison='region', **options)
                self.call('analyze', observations='Original region contrast retained.', limitations='No new state or independent repeat.',
                          next_questions='Only consequential new work.')
                self.worker.checkpoint()
                reopened = reopen_numerical(self.worker.run_root, session.document)
        # Retired allowance metadata remains readable and cannot excuse a
        # changed measured value, even when the altered record is rebound.
        altered = deepcopy(payload)
        for point in altered['result']['families'][0]['points']:
            point['state_error_allowance_nats'] = 10.
        original = deepcopy(altered)
        changed = {'resource': ref['resource'], **numerical.binding(numerical.encoded(altered))}
        ledger = deepcopy(session.ledger)
        ledger['size_analyses'] = [changed]
        numerical.read_derived(None, ledger, lambda r: altered if r == changed else json.loads(session.resources[r['resource']]),
                               ledger['input_bindings'])
        self.assertEqual(altered, original)
        altered['result']['families'][0]['points'][0]['value_nats'] += 1
        changed = {'resource': ref['resource'], **numerical.binding(numerical.encoded(altered))}
        ledger['size_analyses'] = [changed]
        with self.assertRaisesRegex(ValueError, 'original values or physical context'):
            numerical.read_derived(None, ledger, lambda r: altered if r == changed else json.loads(session.resources[r['resource']]),
                                   ledger['input_bindings'])

    def test_entropy_refinement_uses_the_full_sector_union_not_its_anchor(self):
        numerical.prepare_task(self.source, self.root/'entropy-union-input', {**POLICY, 'memory_bytes': 2**30})
        self.worker = Worker(self.root/'entropy-union-run', 'numerical-study', numerical_task=self.root/'entropy-union-input')
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*4}]
        experiment_ids = []
        for momentum in (None, 0, 1):
            sector = {'charges': charges, 'label': [1]}
            if momentum is not None:
                sector['translation'] = {'axes': [0], 'momenta': [momentum]}
            p = self.call('create_experiment', shape=[2, 1], sector=sector, reason='Unsplit charge and a complete momentum partition.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            experiment_ids.append(p)
        refs = []
        for selected in (None, experiment_ids[1:], experiment_ids[1:2], experiment_ids[1:2], experiment_ids[2:]):
            options = {}
            if selected:
                union = self.call('compare_sectors', experiment_ids=selected, charge_label=[1], qs=[1], memory_bytes=2**28,
                                  reason='Keep complete and incomplete partitions distinct.')
                options['sector_analysis'] = union['resource']
            if not selected:
                options['experiment_id'] = experiment_ids[0]
            m = self.call('measure', kind='entanglement', qs=[1],
                          regions=[[0]], memory_bytes=2**28, reason='An entropy belongs to the selected physical frame.', **options)
            refs.append({'measurement': m['resource'], 'state_index': 1, 'region_index': 0})
        options = dict(quantity='entropy_nats', comparison='refinement',
                       correspondence='Same full charge space through two representations; degenerate basis identity is not assumed.',
                       reason='The anchor momentum alone is not the measured union domain.')
        ref = self.call('compare_measurements', samples=refs[:2], **options)
        result = json.loads(self.worker.numerical_session.resources[ref['resource']])
        points = result['result']['families'][0]['points']
        self.assertEqual(points[0]['sector'], points[1]['sector'])
        self.assertNotEqual(points[0]['state_sources'][0]['sector'], points[1]['state_sources'][0]['sector'])
        self.assertIn('source_sector_analysis', points[1]['state_context'])
        self.assertIsNone(result['result']['families'][0]['within_tolerance'])
        # Two separately retained partial unions can describe the identical
        # physical domain. Their resource names do not make different sectors.
        same = self.call('compare_measurements', samples=refs[2:4], **options)
        same_points = json.loads(self.worker.numerical_session.resources[same['resource']])['result']['families'][0]['points']
        self.assertNotEqual(same_points[0]['state_context']['source_sector_analysis'],
                            same_points[1]['state_context']['source_sector_analysis'])
        self.assertEqual(same_points[0]['value_nats'], same_points[1]['value_nats'])
        direct = self.call('measure', experiment_id=experiment_ids[1], kind='entanglement', qs=[1], regions=[[0]],
                           memory_bytes=2**28, reason='The identical block without a sector-union wrapper.')
        self.call('compare_measurements', samples=[refs[2],
            {'measurement': direct['resource'], 'state_index': 1, 'region_index': 0}], **options)
        for point in same_points:
            retained = point['state_context']['source_sector_analysis']['resource']
            self.assertEqual(json.loads(self.worker.numerical_session.resources[retained])['result']['status'],
                             'global_coverage_unresolved')
        with self.assertRaisesRegex(WorkerRefused, 'regions and sector'):
            self.call('compare_measurements', samples=[refs[2], refs[4]], **options)
        with self.assertRaisesRegex(WorkerRefused, 'regions and sector'):
            self.call('compare_measurements', samples=[refs[0], refs[2]], **options)
        with self.assertRaisesRegex(WorkerRefused, 'sector_sequence'):
            self.call('compare_measurements', samples=refs[:2], **{**options, 'comparison': 'size'})

    def test_entropy_methods_follow_actual_sources_and_preserve_completed_views(self):
        self.native_control('_entropy_method_control')

    def _entropy_method_control(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        experiment_ids, union, count, indices = self.mixed_method_union()
        session = self.worker.numerical_session
        options = dict(kind='entanglement', sector_analysis=union['resource'], qs=[count],
                       memory_bytes=2**30, reason='Method attribution follows the measured state.')
        measured = [self.call('measure', regions=[region], **options) for region in ([0], [0, 1])]
        samples = [{'measurement': m['resource'], 'state_index': indices[1], 'region_index': 0} for m in measured]
        contrast = dict(quantity='entropy_nats', comparison='region', correspondence='Same saved iterative source column.',
                        reason='Different ED methods must not inherit the first union member label.')
        ref = self.call('compare_measurements', samples=samples, **contrast)
        payload = json.loads(session.resources[ref['resource']])
        for point in payload['result']['families'][0]['points']:
            self.assertNotIn('method', point)
            self.assertEqual([(s['plan'], s['method']) for s in point['state_sources']],
                             [(experiment_ids[1]['experiment_id'], 'iterative_low_energy')])
        coefficients = np.zeros((count, 1), np.complex128)
        coefficients[np.asarray(indices)-1, 0] = [1/np.sqrt(2), 1j/np.sqrt(2)]
        mixed = [self.call('measure', regions=[region], state_coefficients=obs.matrix_record(coefficients),
                          **options) for region in ([0], [0, 1])]
        comparison = self.call('compare_measurements', **contrast, samples=[{
            'measurement': m['resource'], 'state_index': 1, 'region_index': 0} for m in mixed])
        points = json.loads(session.resources[comparison['resource']])['result']['families'][0]['points']
        self.assertEqual({s['method'] for s in points[0]['state_sources']}, {p['method'] for p in experiment_ids})
        self.assertNotIn('method', points[0])
        # Completed source-list records predate per-source methods. Preserve
        # their original first-member label, even when it was misleading.
        legacy = deepcopy(payload)
        for point in legacy['result']['families'][0]['points']:
            point['method'] = experiment_ids[0]['method']
            for source in point['state_sources']:
                source.pop('method')
        old = session.store('size-analyses/f0003.json', numerical.encoded(legacy))
        session.ledger['size_analyses'].append(old)
        for original, field in ((payload, 'source'), (legacy, 'common')):
            changed = deepcopy(original)
            point = changed['result']['families'][0]['points'][0]
            if field == 'source':
                point['state_sources'][0]['method'] = experiment_ids[0]['method']
            else:
                point['method'] = experiment_ids[1]['method']
            binding = {'resource': ref['resource'], **numerical.binding(numerical.encoded(changed))}
            ledger = deepcopy(session.ledger); ledger['size_analyses'] = [binding]
            with self.assertRaisesRegex(ValueError, 'original values or physical context'):
                numerical.read_derived(None, ledger,
                    lambda r: changed if r == binding else json.loads(session.resources[r['resource']]),
                    ledger['input_bindings'])
        self.call('analyze', observations='Methods belong to each actual source.',
                  limitations='No combined accuracy or phase claim.', next_questions='None in this regression.')
        self.worker.checkpoint()
        original_bytes = dict(session.resources)
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state loading on text analysis')), \
             patch.object(dense, 'solve', side_effect=AssertionError('No new solve on history')):
            reopened = reopen_numerical(self.worker.run_root, session.document)
            numerical.prepare_task(self.source, self.root/'mixed-history-input',
                {**POLICY, 'max_runs': 0, 'memory_bytes': 2**30}, history=blind_history(reopened, session.document))
            self.worker = Worker(self.root/'mixed-history-run', 'numerical-study',
                                 numerical_task=self.root/'mixed-history-input')
            result = self.call('compare_measurements', **contrast,
                samples=[{**s, 'measurement': 'history/s0001/'+s['measurement']} for s in samples])
            fresh = json.loads(self.worker.numerical_session.resources[result['resource']])
            source = fresh['result']['families'][0]['points'][0]['state_sources'][0]
            self.assertEqual(source['method'], 'iterative_low_energy')
            self.assertEqual(source['plan'], 'history/s0001/'+experiment_ids[1]['experiment_id'])
            self.call('analyze', observations='Original mixed-method sources reused.',
                      limitations='No independent repeat.', next_questions='None in this regression.')
            self.worker.checkpoint()
            reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(session.resources, original_bytes)

    def test_union_identity_and_precision_follow_contributing_saved_columns(self):
        from autotqft.realization import mps, observables as obs
        from autotqft.realization.study_handoff import reopen_numerical
        numerical.prepare_task(self.source, self.root/'source-input', {**POLICY, 'memory_bytes': 2**30})
        self.worker = Worker(self.root/'source-run', 'numerical-study', numerical_task=self.root/'source-input')
        session, experiment_ids = self.worker.numerical_session, []
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*4}]
        for momentum, tolerance in ((0, 1e-9), (1, 1e-11)):
            p = self.call('create_experiment', shape=[2, 1], quality_tolerance=tolerance,
                sector={'charges': charges, 'label': [1], 'translation': {'axes': [0], 'momenta': [momentum]}},
                reason='Keep unequal per-source tolerances in the retained evidence.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            experiment_ids.append(p)
        union = self.call('compare_sectors', experiment_ids=experiment_ids, charge_label=[1], qs=[1, 4], memory_bytes=2**28,
                          reason='Bind the full finite charge space and its original columns.')
        base = dict(sector_analysis=union['resource'], kind='entanglement', qs=[1],
                    regions=[[0]], memory_bytes=2**28, reason='No member anchor selects the union state.')
        original = self.call('measure', **base)
        payload = json.loads(session.resources[original['resource']])
        self.assertNotIn('source_run', payload)
        self.assertNotIn('experiment_id', payload['request'])
        with self.assertRaisesRegex(WorkerRefused, 'exactly one source'):
            self.call('measure', experiment_id=experiment_ids[1], **base)
        # These are the old record format, with two different bookkeeping
        # anchors for one physical state. No original run or scalar is changed.
        legacy = []
        for experiment_id in experiment_ids:
            old = deepcopy(payload)
            record = session.runs[experiment_id]
            old['request']['experiment_id'] = experiment_id
            old['source_run'] = {k: record[k] for k in ('resource', 'sha256', 'byte_count')}
            old['spectral_evidence_reference'] = record['prefixes']
            ref = session.store('measurements/m%04d.json' % (len(session.ledger['measurements'])+1), numerical.encoded(old))
            session.ledger['measurements'].append(ref)
            legacy.append(ref)
        sample = lambda r: {'measurement': r['resource'], 'state_index': 1, 'region_index': 0}
        contrast = dict(quantity='entropy_nats', comparison='region',
                        correspondence='Identical saved column through original alternative anchors.',
                        reason='Anchor names and accuracies cannot change physical state identity.')
        with (patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load')),
              patch.object(mps, 'load_result', side_effect=AssertionError('No MPS load'))):
            compared = self.call('compare_measurements', samples=list(map(sample, legacy)), **contrast)
        points = json.loads(session.resources[compared['resource']])['result']['families'][0]['points']
        actual_plan = payload['sector_levels'][0]['source']
        for point in points:
            self.assertEqual([s['plan'] for s in point['state_sources']], [actual_plan])
            self.assertEqual(point['state_sources'][0]['quality'], json.loads(
                session.resources[session.runs[actual_plan]['summary']['resource']])['quality'])
            self.assertNotIn('quality', point)
        levels = json.loads(session.resources[union['resource']])['result']['levels'][:4]
        indices = [next(i for i, row in enumerate(levels) if row['source'] == p) for p in experiment_ids]
        coefficients = np.zeros((4, 1), np.complex128)
        coefficients[indices, 0] = [1/np.sqrt(2), 1j/np.sqrt(2)]
        states = [self.call('measure', **{**base, 'qs': [4], 'regions': [region],
                   'state_coefficients': obs.matrix_record(coefficients)}) for region in ([0], [0, 1])]
        compared = self.call('compare_measurements', samples=list(map(sample, states)), **contrast)
        point = json.loads(session.resources[compared['resource']])['result']['families'][0]['points'][0]
        self.assertEqual({s['quality']['tolerance'] for s in point['state_sources']}, {1e-9, 1e-11})
        for source in point['state_sources']:
            row = source['columns'][0]
            self.assertEqual(row['residual_norm'], source['quality']['residuals'][row['column']-1])
            self.assertEqual(row['column'], levels[indices[experiment_ids.index(source['plan'])]]['sector_index'])
        coefficients[indices[1], 0] *= -1
        opposite = self.call('measure', **{**base, 'qs': [4], 'state_coefficients': obs.matrix_record(coefficients)})
        with self.assertRaisesRegex(WorkerRefused, 'actual measured state'):
            self.call('compare_measurements', samples=[sample(states[0]), sample(opposite)], **contrast)
        self.call('analyze', observations='Original columns and contributing precision retained.',
                  limitations='Coverage remains the union evidence; no superposition accuracy certificate.',
                  next_questions='None for this development control.')
        self.worker.checkpoint()
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No historical state load')):
            reopen_numerical(self.worker.run_root, session.document)

    def test_entropy_region_uses_selected_column_across_union_prefixes_and_text_history(self):
        from autotqft.realization import mps
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        numerical.prepare_task(self.source, self.root/'entropy-column-input', {**POLICY, 'memory_bytes': 2**30})
        self.worker = Worker(self.root/'entropy-column-run', 'numerical-study',
                             numerical_task=self.root/'entropy-column-input')
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*4}]
        experiment_ids = []
        for momentum in (0, 1):
            sector = {'charges': charges, 'label': [1],
                      'translation': {'axes': [0], 'momenta': [momentum]}}
            p = self.call('create_experiment', shape=[2, 1], sector=sector,
                          reason='Retain both momentum blocks of one charge space.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            experiment_ids.append(p)
        union = self.call('compare_sectors', experiment_ids=experiment_ids, charge_label=[1], qs=[1, 2], memory_bytes=2**28,
                          reason='One original union with two requested prefixes.')
        measurements = [self.call('measure', sector_analysis=union['resource'],
            kind='entanglement', qs=[q], regions=[region], memory_bytes=2**29,
            reason='The first saved column is identical across the two prefix requests.')
            for q, region in ((1, [0]), (2, [0, 1]))]
        self.assertTrue(all(m['status'] == 'computed' for m in measurements))
        samples = [{'measurement': m['resource'], 'state_index': 1, 'region_index': 0} for m in measurements]
        options = dict(quantity='entropy_nats', comparison='region',
            correspondence='The same first saved union column on two physical regions.',
            reason='Coverage metadata do not change the selected physical column.')
        session = self.worker.numerical_session
        originals = dict(session.resources)
        for generation in range(2):
            with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load')), \
                 patch.object(mps, 'load_result', side_effect=AssertionError('No native state load')), \
                 patch.object(dense, 'solve', side_effect=AssertionError('No solve')), \
                 patch.object(numerical, 'interpret', side_effect=AssertionError('No Hamiltonian compilation')):
                ref = self.call('compare_measurements', samples=samples, **options)
                current = self.worker.numerical_session
                result = json.loads(current.resources[ref['resource']])['result']
                points = result['families'][0]['points']
                self.assertEqual([p['state_index'] for p in points], [1, 1])
                self.assertNotEqual(points[0]['state_context']['sector_prefix_evidence'],
                                    points[1]['state_context']['sector_prefix_evidence'])
                for point, measurement in zip(points, measurements):
                    original = json.loads(originals[measurement['resource']])
                    self.assertEqual(point['state_context']['sector_prefix_evidence'], original['sector_prefix_evidence'])
                    self.assertEqual(point['value_nats'], original['result']['regions'][0]['states'][0]['entropy_nats'])
                    self.assertNotIn('state_error_allowance_nats', point)
                self.assertEqual(result['convergence'], 'not_certified')
                with self.assertRaisesRegex(WorkerRefused, 'actual measured state'):
                    self.call('compare_measurements', samples=[samples[0], {**samples[1], 'state_index': 2}], **options)
                self.call('analyze', observations='Same-column regional comparison retains distinct coverage evidence.',
                    limitations='Finite saved-state entropies, not ground-state certification.',
                    next_questions='Choose a physical region study only if useful.')
                self.worker.checkpoint()
                reopened = reopen_numerical(self.worker.run_root, current.document)
            if generation == 0:
                numerical.prepare_task(self.source, self.root/'entropy-column-history', {**POLICY, 'max_runs': 0},
                    history=blind_history(reopened, current.document))
                self.worker = Worker(self.root/'entropy-column-followup', 'numerical-study',
                                     numerical_task=self.root/'entropy-column-history')
                samples = [{**s, 'measurement': 'history/s0001/'+s['measurement']} for s in samples]
        self.assertTrue(all(session.resources[k] == v for k, v in originals.items()))

    def test_entropy_region_compares_selected_coefficients_not_other_columns(self):
        experiment_ids = []
        for _ in range(2):
            p = self.call('create_experiment', shape=[2, 1], reason='Independent saved frames must remain distinct.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            experiment_ids.append(p)
        matrices = [None, [[1], [0]], [[1, 0], [0, -1]], [[0], [1]]]
        measured = [self.call('measure', experiment_id=experiment_ids[0], kind='entanglement', qs=[2],
            regions=[[0]], memory_bytes=2**28, reason='Select a column with explicit physical coefficients.',
            **({'state_coefficients': {'real': matrix, 'imaginary': np.zeros_like(matrix).tolist()}} if matrix else {}))
            for matrix in matrices]
        other = self.call('measure', experiment_id=experiment_ids[1], kind='entanglement', qs=[2], regions=[[0]],
                          memory_bytes=2**28, reason='Same model and column index, independently solved frame.')
        samples = [{'measurement': m['resource'], 'state_index': 1, 'region_index': 0} for m in measured]
        options = dict(quantity='entropy_nats', comparison='region',
            correspondence='Only the selected physical column must be identical.',
            reason='Unselected columns and their diagnostics do not define this entropy.')
        complex_states = [self.call('measure', experiment_id=experiment_ids[0], kind='entanglement', qs=[2], regions=[[0]],
            state_coefficients={'real': [[1/np.sqrt(2)], [0]], 'imaginary': [[0], [sign/np.sqrt(2)]]},
            memory_bytes=2**28, reason='Different relative phases define different physical states.')
            for sign in (1, -1)]
        with patch.object(numerical, '_measure_frame', side_effect=dense.ReferenceUnavailable('Unsupported contraction')):
            refused = [self.call('measure', experiment_id=experiment_ids[0], kind='entanglement', qs=[2], regions=[[0]],
                state_coefficients={'real': matrix, 'imaginary': [[0], [0]]}, memory_bytes=1,
                reason='A refused contraction still retains the intended physical state.')
                for matrix in ([[1], [0]], [[0], [1]])]
        self.assertTrue(all(m['status'] == 'computed' for m in measured+complex_states))
        self.assertTrue(all(m['status'] == 'unavailable' for m in refused))
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load')):
            self.call('compare_measurements', samples=samples[:3], **options)
            self.call('compare_measurements', samples=[{**samples[0], 'state_index': 2}, samples[3]], **options)
            missing = self.call('compare_measurements', samples=[samples[0],
                {**samples[0], 'measurement': refused[0]['resource']}], **options)
            result = json.loads(self.worker.numerical_session.resources[missing['resource']])['result']
            self.assertFalse(result['families'][0]['complete_selected_values'])
            with self.assertRaisesRegex(WorkerRefused, 'actual measured state'):
                self.call('compare_measurements', samples=[{**samples[0], 'measurement': m['resource']}
                    for m in complex_states], **options)
            for different in (samples[3], {**samples[0], 'measurement': other['resource']},
                              {**samples[0], 'measurement': refused[1]['resource']}):
                with self.assertRaisesRegex(WorkerRefused, 'actual measured state'):
                    self.call('compare_measurements', samples=[samples[0], different], **options)

    def test_entropy_geometry_comparison_separates_width_length_and_boundary(self):
        numerical.prepare_task(self.source, self.root/'geometry-input', {**POLICY, 'max_runs': 6})
        self.worker = Worker(self.root/'geometry-run', 'numerical-study', numerical_task=self.root/'geometry-input')
        samples = []
        for shape, periodic in (([1, 2], [True, True]), ([2, 2], [True, True]),
                                ([2, 1], [True, True]), ([2, 2], [True, False])):
            p = self.call('create_experiment', shape=shape, periodic=periodic, reason='Contrast geometry with a complete small reference.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            m = self.call('measure', experiment_id=p, kind='entanglement', qs=[1], regions=[[0]], memory_bytes=2**28,
                          reason='Retain the same local factor cut at different physical geometries.')
            samples.append({'measurement': m['resource'], 'state_index': 1, 'region_index': 0})
        options = dict(samples=samples, quantity='entropy_nats', comparison='size', tolerance=1e-8,
                       correspondence='Fixed local cut; same column number does not identify a physical sector.',
                       reason='Do not treat strip growth or boundary changes as a common bulk limit.')
        ref = self.call('compare_measurements', **options)
        result = json.loads(self.worker.numerical_session.resources[ref['resource']])['result']
        self.assertEqual(len(result['families']), 2)
        torus, cylinder = result['families']
        self.assertEqual(len(torus['points']), 3)
        self.assertEqual(len(torus['geometry']['fixed_transverse_extent_families']), 2)
        self.assertEqual(len(torus['geometry']['equal_cell_count_families']), 1)
        self.assertIsNone(cylinder['within_tolerance'])
        self.assertEqual(result['convergence'], 'not_certified')
        self.assertEqual(result['scaling_assessment'], 'not_performed')
        with self.assertRaisesRegex(WorkerRefused, 'identical physical geometry'):
            self.call('compare_measurements', **{**options, 'comparison': 'refinement'})
        with self.assertRaises(WorkerRefused):
            self.call('compare_measurements', **{**options, 'tolerance': float('inf')})
        with self.assertRaisesRegex(WorkerRefused, 'one boundary family'):
            self.call('compare_measurements', **{**options, 'area_law': {
                'boundary_lengths': [1, 2, 3, 4], 'assumptions': 'Invalid pooled torus/cylinder fit.'}})

    def test_entropy_area_law_uses_real_ed_and_reopens_text_history(self):
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        # A longitudinal field gives unequal Schmidt weights. S1 and S2
        # must remain distinct even though both obey the independent-dimer law.
        # A reliable linear fit is useful but does not make this a topological state.
        doc = bell_dimer_model(z_field=.5)
        probability = (1+1/np.sqrt(2))/2
        expected = {'entropy_nats': -probability*np.log(probability)-(1-probability)*np.log(1-probability),
                    'renyi2_nats': -np.log(.75)}
        self.source.write_bytes(numerical.encoded(doc))
        numerical.prepare_task(self.source, self.root/'area-input', {**POLICY, 'max_runs': 5})
        self.worker = Worker(self.root/'area-run', 'numerical-study', numerical_task=self.root/'area-input')
        session = self.worker.numerical_session
        samples = []
        for length in range(1, 5):
            p = self.call('create_experiment', shape=[length, 1], reason='Vary the number of independently cut Bell dimers.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            m = self.call('measure', experiment_id=p, kind='entanglement', qs=[1],
                regions=[list(range(0, 2*length, 2))], memory_bytes=2**28,
                reason='Measure each actual ED ground state across the declared physical partition.')
            samples.append({'measurement': m['resource'], 'state_index': 1, 'region_index': 0})
        options = dict(quantity='entropy_nats', comparison='size',
            correspondence='A factors of independent dimers, one cut bond per cell, same unique ground-state family.',
            area_law={'boundary_lengths': [1, 2, 3, 4], 'assumptions': 'Length counts cut dimer bonds; no TEE interpretation.'},
            reason='Check real retained entropy postprocessing against the analytic Bell-pair law.')
        results = {}
        with patch.object(dense, 'solve', side_effect=AssertionError('No solve during retained analysis')), \
             patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load during analysis')):
            for quantity, slope in expected.items():
                ref = self.call('compare_measurements', samples=samples, **{**options, 'quantity': quantity})
                result = json.loads(session.resources[ref['resource']])['result']
                results[quantity] = result
                self.assertEqual(result['quantity'], quantity)
                self.assertEqual(result['scaling_assessment'], 'empirical_area_law_fit')
                for fit in result['area_law']['fits']:
                    self.assertAlmostEqual(fit['slope_nats_per_length'], slope, places=12)
                    self.assertAlmostEqual(fit['constant_term_nats'], 0., places=12)
                    self.assertNotIn('constant_state_error_allowance_nats', fit)
                self.assertIsNone(result['thermodynamic_gamma'])
        with self.assertRaisesRegex(WorkerRefused, 'region or size'):
            self.call('compare_measurements', samples=samples, **{**options, 'comparison': 'refinement'})
        with self.assertRaises(WorkerRefused):
            self.call('compare_measurements', samples=samples, **{**options, 'area_law': {
                **options['area_law'], 'boundary_lengths': [1, 2, 3, 3]}})
        self.call('analyze', observations='The measured Bell-pair area law agrees with the independent analytic value.',
            limitations='This disconnected partition is not TEE.', next_questions='Other physical claims need their own evidence.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'history-input', POLICY, history=blind_history(reopened, session.document))
        self.worker = Worker(self.root/'history-run', 'numerical-study', numerical_task=self.root/'history-input')
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('Text history has no arrays')):
            for quantity, result in results.items():
                retained = self.call('compare_measurements', samples=[{**s, 'measurement': 'history/s0001/'+s['measurement']}
                                                                   for s in samples], **{**options, 'quantity': quantity})
                later = json.loads(self.worker.numerical_session.resources[retained['resource']])['result']
                self.assertEqual(later['area_law'], result['area_law'])
        self.call('analyze', observations='The original entropy data retain their fitted intercept.',
            limitations='Text-only history supplies no new state accuracy.', next_questions='No duplicate solves.')
        self.worker.checkpoint()
        self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['size_analyses']), 2)

    def research_worker(self, *, legacy=False):
        research = {"question": "Assess the finite low-energy spectrum and its uncertainty.",
                    "resources": {"hypothesis.json": {"kind": "reference",
                        "text": json.dumps({"method": "Compare the finite spectrum and original error evidence."})}}}
        if not legacy:
            research['target_answers'] = 'not_supplied'
        numerical.prepare_task(self.source, self.root / "informed-input", POLICY, research=research)
        self.worker = Worker(self.root / "informed-run", "numerical-study",
                             numerical_task=self.root / "informed-input")
        return research

    def test_general_research_is_readable_without_changing_the_physical_operator(self):
        original = self.worker.numerical_session.document
        research = self.research_worker()
        self.assertEqual(self.worker.numerical_session.document, original)
        description = self.call('describe')
        current = description['research']['current']
        self.assertEqual(current['resource'], 'inputs/research.json')
        self.assertEqual(description['research_question'], research['question'])
        entry = description['research_resources'][0]
        selected = self.call('read', resource=entry['resource'], json_path=entry['json_path'])
        self.assertEqual(json.loads(selected['text']), research['resources']['hypothesis.json'])
        experiment_id = self.call('create_experiment', shape=[1, 1], reason='Inspect the complete spectrum around the proposed q.')
        result = self.call('run', experiment_id=experiment_id['experiment_id'])
        with np.load(self.worker.numerical_session.root / result['arrays']['resource']) as arrays:
            physical = deepcopy(original)
            physical['instance']['shape'] = [1, 1]
            expected = dense.solve(physical, max_dimension=4, tolerance=1e-9)
            np.testing.assert_array_equal(arrays['energies'], expected.energies)
        with self.assertRaises(WorkerRefused):
            self.call('read', resource='../hypothesis.json')
        malformed = deepcopy(research)
        malformed['resources']['../escape.json'] = malformed['resources'].pop('hypothesis.json')
        with self.assertRaises(ValueError):
            numerical.prepare_task(self.source, self.root / 'bad-research', POLICY, research=malformed)

    def test_direct_preparation_and_worker_refuse_target_context(self):
        for ordinal, (exposure, kind) in enumerate([
                ('supplied', 'reference'), (None, 'reference'),
                ('not_supplied', 'category'), ('not_supplied', 'physical_interpretation'),
                ('not_supplied', 'target_aware_analysis')]):
            research = {'question': 'Explicit context intake control.',
                        'resources': {'note.txt': {'kind': kind, 'text': 'Selected context.'}}}
            if exposure is not None:
                research['target_answers'] = exposure
            with self.subTest(exposure=exposure, kind=kind):
                rejected = self.root / ('rejected-%s' % ordinal)
                with self.assertRaises(ValueError):
                    numerical.prepare_task(self.source, rejected, POLICY, research=research)
                self.assertFalse(rejected.exists())
                staged = self.root / ('staged-%s' % ordinal)
                numerical.prepare_task(self.source, staged, POLICY)
                (staged/'research.json').write_bytes(numerical.encoded(research))
                with self.assertRaises(ValueError):
                    Worker(self.root / ('worker-%s' % ordinal), 'numerical-study', numerical_task=staged)

    def test_informed_history_reopens_without_becoming_a_blind_study(self):
        from autotqft.realization import study_handoff as handoff
        original_validator = numerical.validate_research
        # Historical fixture production only; today's reader remains unchanged.
        with patch.object(numerical, 'validate_research',
                          side_effect=lambda value, **_: original_validator(value)):
            research = self.research_worker(legacy=True)
        experiment_id = self.call('create_experiment', shape=[1, 1], reason='Complete finite reference for a hypothesis test.')
        self.call('run', experiment_id=experiment_id['experiment_id'])
        self.call('analyze', observations='The exact finite spectrum is retained.',
                  limitations='The proposed multiplicity is not a physical result.', next_questions='Competing hypotheses.')
        self.worker.checkpoint()
        physical = self.worker.numerical_session.document
        study = handoff.reopen_numerical(self.worker.run_root, physical)
        original = dict(study['files'])
        history = handoff.study_history(study, physical)
        numerical.validate_history(history, physical)
        with self.assertRaisesRegex(ValueError, 'supplied or unknown'):
            handoff.blind_history(study, physical)
        with self.assertRaisesRegex(ValueError, 'supplied or unknown'):
            numerical.prepare_task(self.source, self.root / 'informed-history', {**POLICY, 'max_runs': 0},
                                   history=history, history_run=self.worker.run_root)
        self.assertFalse((self.root/'informed-history').exists())
        # A manually staged task cannot bypass the public preparation check.
        direct = self.root/'direct-history'; direct.mkdir()
        (direct/'model.json').write_bytes(numerical.encoded(physical))
        (direct/'policy.json').write_bytes(numerical.encoded(POLICY))
        (direct/'history.json').write_bytes(numerical.encoded(history))
        with self.assertRaisesRegex(ValueError, 'supplied or unknown'):
            Worker(self.root/'direct-run', 'numerical-study', numerical_task=direct)
        self.assertEqual(handoff.reopen_numerical(self.worker.run_root, physical)['files'], original)

    def test_physical_plan_full_execution_and_frozen_analysis(self):
        self.assertEqual([p["name"] for p in self.worker.hello({})["programs"]], ["numerical-study"])
        p = self.call("create_experiment", shape=[1, 1], reason="Finite input and complete-spectrum check.")
        self.assertEqual(p["dimension"], 4)
        self.assertEqual(p['subspace_tolerance'], numerical.LOW_ENERGY_DEFAULTS['subspace_tolerance'])
        result = self.call("run", experiment_id=p["experiment_id"])
        self.assertEqual(result["status"], "computed")
        arrays = np.load(self.worker.numerical_session.root / result["arrays"]["resource"], allow_pickle=False)
        self.addCleanup(arrays.close)
        reference = deepcopy(self.document)
        reference["instance"]["shape"] = [1, 1]
        expected = dense.solve(reference, max_dimension=4, tolerance=1e-9)
        np.testing.assert_array_equal(arrays["hamiltonian"], expected.matrix)
        np.testing.assert_allclose(arrays["energies"], expected.energies, atol=1e-12)
        record = self.call("analyze", observations="Complete finite results retained.",
                           limitations="One finite instance does not establish bulk physics.", next_questions="Size dependence.")
        self.assertEqual(record["status"], "frozen")
        for verb, args in (("create_experiment", {"reason": "late"}), ("run", {"experiment_id": "p0001"}),
                           ("analyze", {"observations": "replace", "limitations": "none", "next_questions": "none"})):
            with self.assertRaisesRegex(WorkerRefused, "frozen"):
                self.call(verb, **args)
        exported = b"\n".join(self.worker.numerical_session.resources.values())
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", exported)
        self.assertNotIn(b"RESTRICTED_SOURCE_CANARY", exported)
        self.assertEqual(json.loads(self.source.read_bytes()), self.document)

    def test_no_paths_indirect_references_or_other_role_calls(self):
        for key in (str(self.source), "../private-model.json", "file://" + str(self.source),
                    "inputs/../private-model.json", "inputs/%2e%2e/private-model.json", "inputs/category.json",
                    "inputs/model.json#/source_map", "worker/ledger.json"):
            with self.assertRaises(WorkerRefused) as caught:
                self.call("read", resource=key)
            self.assertNotIn(key, str(caught.exception))
        for method in ("finite-symmetry.propose", "lattice-proposal.read"):
            with self.assertRaisesRegex(WorkerRefused, "not served"):
                self.worker.dispatch(method, {})
        with self.assertRaises(WorkerRefused):
            self.call("create_experiment", reason="unsupported code", code="open('private-model.json').read()")
        with self.assertRaises(WorkerRefused):
            self.call("create_experiment", reason="unknown parameter", parameters={"target": 4})

    def test_progress_output_failure_preserves_complete_dense_results(self):
        experiment_id = self.call("create_experiment", shape=[1, 1], reason="Observation failure must not change science.")
        original = self.call("run", experiment_id=experiment_id["experiment_id"])
        repeated = self.call("create_experiment", shape=[1, 1], reason="Same physical input with unavailable progress output.")
        with patch("builtins.print", side_effect=BrokenPipeError("No progress reader")):
            observed_failure = self.call("run", experiment_id=repeated["experiment_id"])
        self.assertEqual(original["status"], "computed")
        self.assertEqual(observed_failure["status"], "computed")
        session = self.worker.numerical_session
        for result in (original, observed_failure):
            self.assertNotIn(result["arrays"]["resource"], session.resources)
            self.assertIn({**result["arrays"], 'readable_as_text': False}, self.call("describe")["resources"])
            with self.assertRaisesRegex(WorkerRefused, "non-text"):
                self.call("read", resource=result["arrays"]["resource"])
        with np.load(session.root / original["arrays"]["resource"], allow_pickle=False) as expected, \
                np.load(session.root / observed_failure["arrays"]["resource"], allow_pickle=False) as actual:
            self.assertEqual(actual.files, expected.files)
            for name in actual.files:
                self.assertEqual(actual[name].dtype, expected[name].dtype)
                np.testing.assert_array_equal(actual[name], expected[name])
        # Inspection must not reload or rehash state archives of prior runs.
        with patch.object(Path, "open", side_effect=AssertionError("No archive reads on describe")):
            self.call("describe")

    def test_inputs_are_an_exact_catalogue_without_aliases_or_metadata(self):
        root = self.root / "input"
        (root / "category.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "only"):
            numerical.Session(self.root / "invalid-input-run", root)
        (root / "category.json").unlink()
        (root / "model.json").unlink()
        (root / "model.json").symlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular"):
            numerical.Session(self.root / "invalid-input-run", root)
        (root / "model.json").unlink()
        (root / "model.json").hardlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular"):
            numerical.Session(self.root / "invalid-input-run", root)
        (root / "model.json").unlink()
        (root / "model.json").write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, "physical-only"):
            numerical.Session(self.root / "invalid-input-run", root)

    def test_observation_allocation_excludes_the_unused_dense_hamiltonian(self):
        import zipfile
        result = self.call("run", experiment_id=self.call("create_experiment", shape=[2, 2], reason="Full finite frame for memory accounting.")["experiment_id"])
        session = self.worker.numerical_session
        with zipfile.ZipFile(session.root / result["arrays"]["resource"]) as archive:
            frame_bytes = sum(archive.getinfo(name+".npy").file_size for name in ("energies", "states"))
            old_estimate = 128*2**20 + 6*sum(info.file_size for info in archive.infolist())
        measured = self.call("measure", experiment_id=result["experiment_id"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                             memory_bytes=2**29, reason="Only the retained state frame is consumed.")
        self.assertEqual(measured["status"], "computed")
        estimate = measured["resource_estimate"]
        self.assertEqual(estimate["loaded_frame_bytes"], frame_bytes)
        incremental = estimate['estimated_peak_bytes'] - estimate['resident_overhead_bytes']
        self.assertLess(incremental, old_estimate)
        self.assertNotIn('prior_solver_workspace_bytes', estimate)
        self.assertGreaterEqual(estimate['calculation']['estimated_peak_bytes'], estimate['estimated_peak_bytes'])

    def test_snapshot_and_pagination_preserve_complete_input(self):
        session = self.worker.numerical_session
        (self.root / "input/model.json").write_text("{}")
        first = self.call("read", resource="inputs/model.json", characters=13)
        second = self.call("read", resource="inputs/model.json", offset=first["next_offset"], characters=100000)
        self.assertIsNone(second["next_offset"])
        self.assertEqual((first["text"] + second["text"]).encode(), session.resources["inputs/model.json"])

    def test_ed_mps_projection_options_and_physical_checks_survive_reopen(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.mps_test import OPTIONS
        from autotqft.realization.study_handoff import reopen_numerical
        session = self.worker.numerical_session
        retained = []
        for method in ('dense', 'dmrg'):
            options = {'mps_options': OPTIONS} if method == 'dmrg' else {}
            experiment = self.call('create_experiment', shape=[2, 1], method=method,
                reason='Match the public projection interface on complete small ED and native MPS.', **options)
            self.assertEqual(self.call('run', experiment_id=experiment['experiment_id'])['status'], 'computed')
            request = dict(experiment_id=experiment['experiment_id'], kind='mapping_class',
                action=[{'factor_permutation': [0, 1, 2, 3]}],
                mapping_class='identity', cycle_action=[[1, 0], [0, 1]],
                framing='Finite identity check only.', memory_bytes=2**30,
                reason='Retain raw values and the explicitly selected empirical check.')
            if method == 'dense':
                request['qs'] = [1]
            for tolerance in (1e-5, .02):
                ref = self.call('measure', **request, tolerance=tolerance)
                value = json.loads(session.resources[ref['resource']])['result']
                self.assertEqual(value['tolerance'], tolerance)
                self.assertEqual(value['span_rank'], 1)
                self.assertEqual(value['status'], 'computed_conditional')
                np.testing.assert_allclose(obs.matrix_from_record(value['matrix']), [[1.]], atol=1e-12)
                retained.append((ref['resource'], session.resources[ref['resource']]))
            bad = {**request, 'action': [{'factor_indices': [0],
                'matrix': obs.matrix_record(np.diag([1.0001, 1.]))}]}
            rejected = self.call('measure', **bad, tolerance=.02)
            self.assertEqual(rejected['status'], 'unavailable')
            failure = json.loads(session.resources[rejected['resource']])
            self.assertNotIn('result', failure)
            self.assertIn('unitary and parity even', failure['reason'])
        self.call('analyze', observations='ED/MPS projection diagnostics use the requested check.',
            limitations='Small identity and invalid-gate controls, not modular identification.',
            next_questions='Retained interacting physical measurements.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened['measurements']), 6)
        for resource, original in retained:
            self.assertEqual(reopened['files'][resource], original)

    def test_physical_action_rejection_is_actionable_and_correctable(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import reopen_numerical
        experiment = self.call('create_experiment', shape=[2, 1], method='dense',
            reason='Complete small ED for ordered physical-gate request recovery.')
        self.call('run', experiment_id=experiment['experiment_id'])
        session = self.worker.numerical_session
        request = dict(experiment_id=experiment['experiment_id'], kind='mapping_class', qs=[2],
            mapping_class='identity', cycle_action=[[1, 0], [0, 1]], framing='Input control only.',
            reason='A rejected circuit is not evidence against its Hamiltonian.')
        with self.assertRaisesRegex(WorkerRefused, r'action\[0\].factor_indices'):
            self.call('measure', **request,
                action=[{'factor_indices': [2, 1], 'matrix': obs.matrix_record(np.eye(4))}])
        self.assertFalse(session.ledger.get('measurements'))
        # A syntactically valid request whose operation fails the actual
        # numerical check still retains that failure and its original reason.
        failed = self.call('measure', **request,
            action=[{'factor_indices': [1, 2], 'matrix': obs.matrix_record(2*np.eye(4))}])
        rejected = json.loads(session.resources[failed['resource']])
        self.assertEqual(rejected['status'], 'unavailable')
        self.assertIn('unitary and parity even', rejected['reason'])
        self.assertNotIn('result', rejected)
        corrected = self.call('measure', **request,
            action=[{'factor_indices': [1, 2], 'matrix': obs.matrix_record(np.eye(4))}])
        value = json.loads(session.resources[corrected['resource']])
        self.assertEqual(value['status'], 'computed')
        np.testing.assert_allclose(obs.matrix_from_record(value['result']['matrix']), np.eye(2), atol=1e-12)
        # Unexpected implementation errors must not expose private diagnostics
        # or be relabelled as a correctable physical request.
        with patch.object(obs, 'unitary_action', side_effect=ValueError(str(self.root))):
            broken = self.call('measure', **request,
                action=[{'factor_indices': [1, 2], 'matrix': obs.matrix_record(np.eye(4))}])
        failure = json.loads(session.resources[broken['resource']])
        self.assertEqual(failure['status'], 'implementation_failure')
        self.assertNotIn(str(self.root), json.dumps(failure))
        self.call('analyze', observations='A corrected physical request computes the identity.',
            limitations='Invalid and unexpected failures have no physical result.', next_questions='No larger solve needed.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        for ref in (failed, corrected, broken):
            self.assertEqual(reopened['files'][ref['resource']], session.resources[ref['resource']])

    def test_research_pause_without_results_resumes_without_a_fake_analysis(self):
        from autotqft.realization.study_handoff import reopen_numerical
        original = self.worker
        reason = "No useful executable experiment is selected yet; resume when that question is resolved."
        result = self.call("pause", reason=reason, resources=["inputs/model.md"])
        self.assertEqual(result["status"], "research_paused")
        original.checkpoint()
        physical = original.numerical_session.document
        reopened = reopen_numerical(original.run_root, physical, stage="research")
        self.assertEqual(reopened["research_pause"]["reason"], reason)
        self.assertEqual(reopened["runs"], [])
        self.assertIsNone(reopened["analysis"])
        with self.assertRaises(ValueError):
            reopen_numerical(original.run_root, physical)
        with self.assertRaises(WorkerRefused):
            self.call("create_experiment", shape=[1, 1], reason="Mutation requires explicit continuation.")
        original.checkpoint()
        original.close()
        self.worker = Worker(self.root / "continued", "numerical-study", numerical_task=self.root / "input",
                             numerical_context=original.run_root)
        self.assertIsNone(self.call("describe")["research_pause"])
        planned = self.call("create_experiment", shape=[1, 1], reason="A useful tiny question is now selected.")
        self.assertEqual(self.call("run", experiment_id=planned["experiment_id"])["status"], "computed")
        self.call("analyze", observations="Retained finite evidence.", limitations="No thermodynamic claim.",
                  next_questions="No further experiment in this control.")
        self.worker.checkpoint()
        self.assertIsNotNone(reopen_numerical(self.worker.run_root, physical)["analysis"])
        self.assertEqual(reopen_numerical(original.run_root, physical, stage="research")["research_pause"]["reason"], reason)

    def test_unfinished_context_restores_plans_observations_and_sizes_without_solving(self):
        import hashlib
        from autotqft.realization import low_energy
        from autotqft.realization.study_handoff import reopen_numerical
        done = self.call("create_experiment", shape=[1, 1], reason="Complete one finite instance.")
        self.call("run", experiment_id=done["experiment_id"])
        pending = self.call("create_experiment", shape=[2, 1], reason="Retain an unsubmitted research choice.")
        self.call("measure", experiment_id=done["experiment_id"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                  memory_bytes=2**29, reason="A completed physical observation.")
        self.call("compare_sizes", experiment_ids=[done["experiment_id"], pending["experiment_id"]], reason="Preserve an incomplete size series.")
        self.worker.checkpoint()
        original = self.worker
        original_files = {str(p.relative_to(original.run_root)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in original.run_root.rglob("*") if p.is_file() and p.name != 'storage.json'}
        original.close()
        with patch.object(dense, "solve", side_effect=AssertionError("No solve on restoration")), \
             patch.object(low_energy, "solve_iterative", side_effect=AssertionError("No solve on restoration")):
            self.worker = Worker(self.root / "continued", "numerical-study", numerical_task=self.root / "input",
                                 numerical_context=original.run_root)
            session = self.worker.numerical_session
            self.assertEqual(session.ledger, original.numerical_session.ledger)
            self.assertEqual(session.experiments, original.numerical_session.experiments)
            self.assertFalse(hasattr(session, 'workspace_reserve'))
            self.assertFalse(any(k.endswith(".npz") for k in session.resources))
            observed = self.call("measure", experiment_id=done["experiment_id"], kind="entanglement", qs=[1], regions=[[0]],
                                 memory_bytes=2**29, reason="A new observation of the original frame.")
            self.assertEqual(observed["status"], "computed")
        self.assertEqual(self.call("run", experiment_id=pending["experiment_id"])["status"], "computed")
        self.call("analyze", observations="Continued original research.", limitations="No bulk conclusion.", next_questions="Other sizes.")
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened["runs"]), 2)
        self.assertEqual(len(reopened["measurements"]), 2)
        self.assertEqual(len(reopened["size_analyses"]), 1)
        self.assertEqual(original_files, {name: hashlib.sha256((original.run_root/name).read_bytes()).hexdigest()
                                         for name in original_files})
        self.assertEqual(session.root, original.numerical_session.root)
        self.assertFalse((self.worker.run_root/'numerical').exists())
        self.assertEqual(len(reopen_numerical(original.run_root, session.document, stage='research')['runs']), 1)

    def test_context_refuses_changed_policy_and_recovers_uncheckpointed_writes(self):
        experiment_id = self.call("create_experiment", shape=[1, 1], reason="Retained initial choice.")
        self.worker.checkpoint()
        numerical.prepare_task(self.source, self.root / "changed-input", {**POLICY, "max_runs": 4})
        self.call("run", experiment_id=experiment_id["experiment_id"])
        with self.assertRaisesRegex(ValueError, "active writer"):
            Worker(self.root / "incomplete", "numerical-study", numerical_task=self.root / "input",
                   numerical_context=self.worker.run_root)
        # Simulate process loss before this synchronous result's checkpoint.
        previous = self.worker.run_root
        self.worker.close()
        with self.assertRaisesRegex(ValueError, "original physical task"):
            Worker(self.root / "changed", "numerical-study", numerical_task=self.root / "changed-input",
                   numerical_context=previous)
        self.worker = Worker(self.root/'recovered', 'numerical-study', numerical_task=self.root/'input',
                             numerical_context=previous)
        self.assertEqual(self.worker.numerical_session.runs, {})
        self.call('run', experiment_id=experiment_id['experiment_id'])
        self.worker.checkpoint()
        self.call("measure", experiment_id=experiment_id["experiment_id"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                  memory_bytes=2**29, reason="Observation interrupted before checkpoint.")
        previous = self.worker.run_root
        self.worker.close()
        self.worker = Worker(self.root/'recovered-observation', 'numerical-study', numerical_task=self.root/'input',
                             numerical_context=previous)
        self.assertEqual(self.worker.numerical_session.ledger.get('measurements', []), [])
        self.call('measure', experiment_id=experiment_id['experiment_id'], kind='local', qs=[1], factor_indices=[0], pairs=[],
                  reason='Repeat the unaccepted measurement, retaining the interrupted output for review.')
        self.worker.checkpoint()
        self.call("analyze", observations="Frozen evidence.", limitations="Finite instance.", next_questions="Fresh blind history.")
        self.worker.checkpoint()
        self.worker.close()
        with self.assertRaisesRegex(ValueError, "unfinished research"):
            Worker(self.root / "frozen", "numerical-study", numerical_task=self.root / "input",
                   numerical_context=self.worker.run_root)

    def test_continuation_preserves_request_errors_without_counting_them_as_new(self):
        import hashlib
        import os
        from autotqft.dshworker import serve
        from autotqft.realization.study_handoff import reopen_numerical

        def turn(name, calls, context=None):
            directory = self.root / name
            env = {"AUTOTQFT_RUN_ROOT": str(directory), "AUTOTQFT_PROGRAM": "numerical-study",
                   "AUTOTQFT_NUMERICAL_TASK": str(self.root / "input")}
            if context is not None:
                env["AUTOTQFT_NUMERICAL_CONTEXT"] = str(context)
            frames = [json.dumps({"id": i, "method": "numerical-study." + verb, "params": params})
                      for i, (verb, params) in enumerate(calls)]
            with patch.dict(os.environ, env, clear=True):
                serve(io.StringIO("\n".join(frames) + "\n"), io.StringIO())
            return directory

        original = turn("errors-original", [("read", {"resource": "unprovided"}),
            ("create_experiment", {"shape": [1, 1], "reason": "Retain one finite experiment."})])
        before = {p.relative_to(original): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in original.rglob("*") if p.is_file() and p.name != 'storage.json'}
        physical = self.worker.numerical_session.document
        initial = reopen_numerical(original, physical, stage="research")["request_errors"]
        self.assertEqual(len(initial), 1)
        continued = turn("errors-continued", [("run", {"experiment_id": "unknown"})], original)
        inherited = reopen_numerical(continued, physical, stage="research")["request_errors"]
        self.assertEqual(len(inherited), 2)
        self.assertEqual(inherited[:1], initial)
        current_errors = json.loads((continued / "worker/ledger.json").read_bytes())["errors"]
        self.assertEqual(len(current_errors), 1)
        final = turn("errors-final", [("run", {"experiment_id": "p0001"}),
            ("analyze", {"observations": "Original finite experiment completed.",
                         "limitations": "No bulk conclusion.", "next_questions": "Other sizes."})], continued)
        self.assertEqual(reopen_numerical(final, physical)["request_errors"], inherited)
        self.assertEqual(json.loads((final / "worker/ledger.json").read_bytes())["errors"], [])
        self.assertEqual(before, {name: hashlib.sha256((original/name).read_bytes()).hexdigest() for name in before})

    def test_error_only_checkpoint_cannot_replace_the_current_accepted_record(self):
        import os
        from autotqft.dshworker import serve
        from autotqft.realization import study_handoff as handoff

        original = self.worker.run_root
        physical = self.worker.numerical_session.document
        self.worker.close()
        latest = self.root/'error-only'
        env = {'AUTOTQFT_RUN_ROOT': str(latest), 'AUTOTQFT_PROGRAM': 'numerical-study',
               'AUTOTQFT_NUMERICAL_TASK': str(self.root/'input'),
               'AUTOTQFT_NUMERICAL_CONTEXT': str(original)}
        frame = json.dumps({'id': 0, 'method': 'numerical-study.read', 'params': {'resource': 'absent'}})
        with patch.dict(os.environ, env, clear=True):
            serve(io.StringIO(frame+'\n'), io.StringIO())
        before = (latest/'worker/ledger.json').read_bytes()
        original_record = json.loads((original/'worker/ledger.json').read_bytes())
        latest_record = json.loads(before)
        self.assertEqual(original_record['numerical_study'], latest_record['numerical_study'])
        self.assertEqual(len(latest_record['errors']), 1)
        storage_before = (original/'numerical/storage.json').read_bytes()
        stale = self.root/'stale-error-only'
        with patch.object(handoff, 'reopen_numerical', side_effect=AssertionError('Reject stale context before reading states')), \
             self.assertRaisesRegex(ValueError, 'precedes accepted research'):
            Worker(stale, 'numerical-study', numerical_task=self.root/'input', numerical_context=original)
        self.assertFalse((stale/'worker/ledger.json').exists())
        self.assertFalse((stale/'worker/numerical-root.json').exists())
        self.assertEqual((latest/'worker/ledger.json').read_bytes(), before)
        self.assertEqual((original/'numerical/storage.json').read_bytes(), storage_before)
        self.worker = Worker(self.root/'latest-errors-resumed', 'numerical-study',
                             numerical_task=self.root/'input', numerical_context=latest)
        errors = handoff.reopen_numerical(self.worker.run_root, physical, stage='research')['request_errors']
        self.assertEqual(len(errors), 1)
        self.assertEqual(self.worker.ledger['errors'], [])

    def test_large_read_remains_complete_through_explicit_pages(self):
        content = "\x01" * (numerical.PAGE_CHARACTERS + 10)
        self.worker.numerical_session.store("long.txt", content.encode())
        first = self.call("read", resource="long.txt", characters=1000000)
        self.assertEqual(first["next_offset"], numerical.PAGE_CHARACTERS)
        self.assertLess(len(json.dumps(first).encode()), 50000)
        second = self.call("read", resource="long.txt", offset=first["next_offset"], characters=1000000)
        self.assertIsNone(second["next_offset"])
        self.assertEqual(first["text"] + second["text"], content)

    def test_out_of_scope_preflight_does_not_spend_solve_slots_after_reconnection(self):
        from autotqft.realization.study_handoff import reopen_numerical
        memory = 256 * 2**20
        task = self.root / 'one-solve-task'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_runs': 1, 'memory_bytes': memory})
        self.worker = Worker(self.root / 'preflight-run', 'numerical-study', numerical_task=task)
        with patch.object(dense, 'solve') as solve:
            for _ in range(3):
                p = self.call('create_experiment', shape=[100, 100], reason='Outside the explicitly selected geometry scope.')
                self.assertEqual(p['availability'], 'cell_budget_exceeded_before_expansion')
                self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'unavailable')
            solve.assert_not_called()
        budget = self.call('describe')['experiment_budget']
        self.assertEqual((budget['committed_runs'], budget['remaining_runs'], budget['preflight_nonresults']), (0, 1, 3))
        self.worker.checkpoint()
        previous = self.worker.run_root
        self.worker.close()
        self.worker = Worker(self.root / 'replanned-run', 'numerical-study', numerical_task=task,
                             numerical_context=previous)
        self.assertEqual(self.call('guide')['experiment_budget'], budget)
        p = self.call('create_experiment', reason='Same model and allocation with the original estimator restored.')
        self.assertEqual(p['availability'], 'ready')
        self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'computed')
        budget = self.call('describe')['experiment_budget']
        self.assertEqual((budget['committed_runs'], budget['remaining_runs']), (1, 0))
        p = self.call('create_experiment', reason='A second actual solve still needs a new allocation.')
        with self.assertRaisesRegex(WorkerRefused, 'count'):
            self.call('run', experiment_id=p['experiment_id'])
        # Exhausting solves does not prevent retention of a further preflight nonresult.
        p = self.call('create_experiment', shape=[100, 100], reason='Retain an unavailable geometry without solving.')
        self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'unavailable')
        self.call('analyze', observations='Four preflight nonresults and one complete finite spectrum.',
                  limitations='Resource refusals are not physical evidence.', next_questions='Independent finite-size evidence.')
        self.worker.checkpoint()
        retained = reopen_numerical(self.worker.run_root, self.worker.numerical_session.document)
        self.assertEqual([r['status'] for r in retained['attempts']], ['unavailable'] * 3 + ['computed', 'unavailable'])

    def test_zero_solve_budget_still_retains_preflight_nonresults(self):
        task = self.root / 'no-solve-task'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_runs': 0})
        self.worker = Worker(self.root / 'no-solve-run', 'numerical-study', numerical_task=task)
        p = self.call('create_experiment', shape=[100, 100], reason='Record an out-of-scope geometry without running.')
        with patch.object(dense, 'solve') as solve:
            self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'unavailable')
            solve.assert_not_called()
        p = self.call('create_experiment', reason='A ready plan is not permission to compute with zero solve slots.')
        with self.assertRaisesRegex(WorkerRefused, 'count'):
            self.call('run', experiment_id=p['experiment_id'])

    def test_inapplicable_budget_and_admitted_failures_remain_distinct(self):
        refused = self.call("create_experiment", shape=[1000000, 1000000], reason="Budget refusal before expansion.")
        self.assertEqual(refused["availability"], "cell_budget_exceeded_before_expansion")
        self.assertIsNone(refused["dimension"])
        for exception, status in ((dense.ReferenceUnavailable("unsupported reference"), "unavailable"),
                                  (dense.PhysicalCheckFailed("not Hermitian"), "physical_check_failed"),
                                  (dense.NumericalQualityFailed("bad eigenbasis"), "quality_failed")):
            experiment_id = self.call("create_experiment", reason="Typed failure retention control.")
            with patch.object(dense, "solve", side_effect=exception):
                result = self.call("run", experiment_id=experiment_id["experiment_id"])
            self.assertEqual(result["status"], status)
        experiment_id = self.call("create_experiment", reason="Over session budget.")
        with self.assertRaisesRegex(WorkerRefused, "count"):
            self.call("run", experiment_id=experiment_id["experiment_id"])
        self.call("analyze", observations="All three attempts failed for separate reasons.",
                  limitations="No computed spectrum.", next_questions="Resolve the respective consumer failures.")
        analysis = json.loads(self.worker.numerical_session.resources["analysis.json"])
        self.assertEqual(len(analysis["runs"]), 3)

    def test_implementation_failure_is_retained_without_private_diagnostics(self):
        experiment_id = self.call("create_experiment", reason="Unexpected backend failure control.")
        with patch.object(dense, "solve", side_effect=RuntimeError(str(self.source))):
            result = self.call("run", experiment_id=experiment_id["experiment_id"])
        self.assertEqual(result["status"], "implementation_failure")
        self.assertNotIn(str(self.source), json.dumps(result))
        self.call("analyze", observations="The only admitted attempt failed operationally.",
                  limitations="No spectrum was obtained.", next_questions="Repair the consumer.")
        analysis = json.loads(self.worker.numerical_session.resources["analysis.json"])
        self.assertEqual(analysis["runs"][0]["sha256"], result["sha256"])

    def test_dimension_refusal_precedes_assembly(self):
        experiment_id = self.call("create_experiment", shape=[4, 2], reason="Check applicability before matrix allocation.")
        self.assertEqual(experiment_id["availability"], "dimension_budget_exceeded")
        with patch.object(dense, "solve", side_effect=AssertionError("must not solve")):
            result = self.call("run", experiment_id=experiment_id["experiment_id"])
        self.assertEqual(result["status"], "unavailable")

    def test_policy_rejects_target_fields_and_nonfinite_numbers(self):
        for policy in ({**POLICY, "target_rank": 4}, {**POLICY, "quality_tolerance": float("inf")},
                       {**POLICY, "max_dimension": True}):
            with self.assertRaises(Exception):
                numerical.validate_policy(policy)

    def test_window_choices_do_not_change_the_physical_input_or_study_limits(self):
        session = self.worker.numerical_session
        original_model, original_policy = deepcopy(session.document), deepcopy(session.policy)
        requests = []
        for initial, ceiling in ((2, 4), (4, 8)):
            request = self.call('create_experiment', method='matrix_free', low_energy={
                'dense_pilot_max_dimension': 1, 'initial_count': initial,
                'max_count': ceiling, 'memory_bytes': 2**30},
                reason='Choose a follow-up window from numerical evidence.')
            self.assertEqual(request['availability'], 'ready')
            self.assertEqual(request['solver_options']['initial_count'], initial)
            self.assertEqual(request['solver_options']['max_count'], ceiling)
            requests.append(request)
        self.assertEqual(requests[0]['model']['sha256'], requests[1]['model']['sha256'])
        self.assertEqual(session.document, original_model)
        self.assertEqual(session.policy, original_policy)
        self.assertNotIn('low_energy', session.document)

    def test_all_prefixes_preserve_final_missing_exterior(self):
        result = dense.spectral_prefixes({"energies": [0, 0.0001, 1, 2],
                                         "quality": {"ordered_energy_error_estimate": 1e-6}})
        rows = result["prefixes"]
        self.assertEqual([r["q"] for r in rows], [1, 2, 3, 4])
        self.assertEqual(rows[0]["splitting_plus_error"], 0)
        self.assertAlmostEqual(rows[1]["exterior_gap_minus_error"], 0.999898)
        self.assertIsNone(rows[-1]["exterior_gap"])
        self.assertFalse(rows[-1]["exterior_covered"])


class DirectExperimentTest(unittest.TestCase):
    def test_sector_sequence_is_explicit_for_fits_and_retained_for_raw_comparisons(self):
        ids = []
        for n in (3, 4):
            selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*n}], 'label': [1]}
            p = self.call('create_experiment', shape=[n], sector=selection, reason='Compare fixed one-particle sectors.')
            ids.append(p['experiment_id'])
            self.assertEqual(self.call('run', experiment_id=p['experiment_id'])['status'], 'computed')
        assumptions = {'coordinates': [{'shape': [n], 'length': n} for n in (3, 4)],
            'models': [{'id': 'constant', 'powers': [], 'remainder_amplitude': 0, 'remainder_power': 1}]}
        with self.assertRaisesRegex(WorkerRefused, 'sector_sequence'):
            self.call('compare_sizes', experiment_ids=ids, finite_size=assumptions, reason='Unspecified charge sequence.')
        ref = self.call('compare_sizes', experiment_ids=ids, finite_size=assumptions,
            sector_sequence='Fixed particle number one; the density tends to zero.', reason='Conditional sector study.')
        result = json.loads(self.worker.numerical_session.resources[ref['resource']])['result']
        self.assertEqual(len(result['sector_sequence']['selections']), 2)
        self.assertIn('selected charge sectors', result['finite_size_assessment']['sector_scope'])
        self.assertIsNone(result['bulk_gap'])

    def test_sector_transport_retains_selected_scope_and_refuses_coordinate_changes(self):
        from autotqft.realization import observables as obs
        from autotqft.realization.study_handoff import reopen_numerical
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*4}]
        p = self.call('create_experiment', shape=[4], sector={'charges': charges, 'label': [1]}, reason='Selected-sector path.')['experiment_id']
        self.call('run', experiment_id=p)
        defaults = dict(experiment_id=p, kind='transport', qs=[1], path_experiment_ids=[p, p], memory_bytes=2**30,
                        reason='A constant path in the original physical sector.')
        measured = self.call('measure', **defaults)
        self.assertEqual(measured['status'], 'computed')
        session = self.worker.numerical_session
        value = json.loads(session.resources[measured['resource']])['result']
        self.assertEqual(value['sampled_evidence'][0]['coverage_scope'], 'explicit_selected_sector')
        np.testing.assert_allclose(obs.matrix_from_record(value['holonomy']), [[1]], atol=1e-13)
        changed = self.call('create_experiment', shape=[4], sector={'charges': charges, 'label': [2]}, reason='Different invariant coordinates.')['experiment_id']
        self.call('run', experiment_id=changed)
        with self.assertRaisesRegex(WorkerRefused, 'selected sector'):
            self.call('measure', **{**defaults, 'path_experiment_ids': [p, changed, p]})
        unsupported = self.call('measure', **defaults, action=[{'factor_indices': [0], 'matrix': obs.matrix_record(np.eye(2))}])
        self.assertEqual(unsupported['status'], 'unavailable')
        self.call('analyze', observations='Original compressed coordinates support identity closure.',
            limitations='No claim on unsolved charge sectors or projected endpoint action.', next_questions='General endpoint actions.')
        self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 2)

    def test_compressed_tee_and_mes_use_retained_physical_coordinates(self):
        from autotqft.realization import observables, topological_observables as topo, conserved_sectors
        from types import SimpleNamespace
        p = self.call('create_experiment', shape=[4], sector={'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}],
            'label': [2]}, reason='Test compressed physical measurement consumers.')
        self.call('run', experiment_id=p['experiment_id'])
        frame = numerical.retained_frame(self.worker.numerical_session, p['experiment_id'], 2**30)
        full = SimpleNamespace(model=frame.model, states=conserved_sectors.lift(frame.states, frame.physical_indices, 16),
                               energies=frame.energies, quality=frame.quality)
        request = {'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill'}
        measured = self.call('measure', experiment_id=p['experiment_id'], kind='tee', qs=[2], memory_bytes=2**30,
                             reason='Finite subtraction identity; no topological claim.', **request)
        self.assertEqual(measured['status'], 'computed')
        actual = json.loads(self.worker.numerical_session.resources[measured['resource']])['result']
        expected = topo.tee(full, 2, **request)
        for a, b in zip(actual['terms'], expected['terms']):
            np.testing.assert_allclose(a['entropy_nats'], b['entropy_nats'], atol=1e-13)
        self.assertIsNone(actual['thermodynamic_gamma'])
        ref = self.call('measure', experiment_id=p['experiment_id'], kind='mes', qs=[2], regions=[[0, 2]],
            mes_options={'starts': 8, 'seed': 912}, memory_bytes=2**30,
            reason='Search the explicitly supplied span without changing its physical interpretation.')
        self.assertEqual(ref['status'], 'computed')
        self.assertEqual(json.loads(self.worker.numerical_session.resources[ref['resource']])['result']['source_count'], 2)

    def test_shared_scan_and_boundary_comparison_preserve_ordinary_results(self):
        scan = self.call("create_experiment", instances=[{"shape": [3]}, {"shape": [4]},
                                            {"shape": [3], "periodic": [True]}])
        self.assertEqual(scan["experiment_count"], 3)
        self.assertEqual(len({p["policy_binding"]["sha256"] for p in scan["experiments"]}), 1)
        ids = [p["experiment_id"] for p in scan["experiments"]]
        for key in ids:
            self.assertEqual(self.call("run", experiment_id=key)["status"], "computed")
        session = self.worker.numerical_session
        original = {key: json.loads(session.resources[session.runs[key]["prefixes"]["resource"]])
                    for key in ids}
        ref = self.call("compare_sizes", experiment_ids=ids, qs=[1, 2, 3], reason="Compare open and periodic finite evidence.")
        result = json.loads(session.resources[ref["resource"]])["result"]
        self.assertEqual(result["status"], "geometry_families_available")
        self.assertEqual([f["result"]["computed_spectrum_sizes"] for f in result["families"]], [2, 1])
        self.assertEqual([f["periodic"] for f in result["families"]], [[False], [True]])
        supported = []
        for family in result["families"]:
            for series in family["result"]["series"]:
                for point in series["points"]:
                    expected = original[point["plan"]]["prefixes"][series["q"]-1]["gap_assessment"]
                    self.assertEqual(point["gap_assessment"], expected)
                    supported.append(expected["subspace_supported"])
        self.assertIn(True, supported)
        self.assertIn(False, supported)
        self.assertIsNone(result["bulk_gap"])
        extra = self.call("create_experiment", shape=[5])
        self.assertEqual(extra["experiment_id"], "p0004")
        assumptions = {"coordinates": [{"shape": [3], "length": 3}],
                       "models": [{"id": "constant", "powers": [], "remainder_amplitude": 0, "remainder_power": 1}]}
        with self.assertRaisesRegex(WorkerRefused, "boundary family"):
            self.call("compare_sizes", experiment_ids=ids, finite_size=assumptions, reason="Invalid mixed-boundary fit.")
        self.call("analyze", observations="Separate boundary series retained.", limitations="Finite data.", next_questions="Increase width.")

    def test_invalid_shared_scan_does_not_leave_partial_plans(self):
        for instances in ([{"shape": [3]}, {"shape": [3], "periodic": [False]}],
                          [{"shape": [3]}, {"shape": [3, 4]}],
                          [{"shape": [3], "low_energy": {}}]):
            with self.assertRaises(WorkerRefused):
                self.call("create_experiment", instances=instances)
            self.assertFalse(self.worker.numerical_session.experiments)

    def setUp(self):
        from autotqft.realization.ed_size_controls import translated_chain
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(numerical.encoded(translated_chain("fermion_massive", 3)))
        self.policy = {"max_dimension": 256, "max_cells": 8, "max_runs": 5,
                       "quality_tolerance": 1e-9, "memory_bytes": 2**30}
        numerical.prepare_task(self.source, self.root / "task", self.policy)
        self.worker = Worker(self.root / "run", "numerical-study", numerical_task=self.root / "task")

    def call(self, verb, **params):
        result = self.worker.dispatch("numerical-study." + verb, params)
        self.worker.checkpoint()
        return result

    def finite(self, size):
        experiment_id = self.call("create_experiment", shape=[size], reason="Compare an independently selected finite instance.")
        return self.call("run", experiment_id=experiment_id["experiment_id"])

    def test_independent_supports_match_analytic_fermion_observations_without_solving(self):
        import hashlib
        import math
        import sympy as sp
        from autotqft.realization import low_energy
        result = self.finite(3)
        session = self.worker.numerical_session
        archive = session.root / result["arrays"]["resource"]
        before = hashlib.sha256(archive.read_bytes()).hexdigest()
        with patch.object(dense, "solve", side_effect=AssertionError("No repeated ED")), \
             patch.object(numerical.spectral_window, "screen", side_effect=AssertionError("Reuse the bound spectral view")), \
             patch.object(low_energy, "solve_iterative", side_effect=AssertionError("No repeated ED")):
            local = self.call("measure", experiment_id=result["experiment_id"], kind="local", qs=[1, 2, 3],
                              factor_indices=[0], pairs=[[0, 2]], memory_bytes=2**30,
                              reason="Selected physical projections and correlations, including a broad prefix.")
            entropy = self.call("measure", experiment_id=result["experiment_id"], kind="entanglement", qs=[1, 2],
                                regions=[[0]], memory_bytes=2**30, reason="One declared physical cut.")
            model = numerical.interpret(session.experiments[result["experiment_id"]][0])
            # The submitted microscopic operator IDs survive physical-only
            # normalization; no second geometry or name-to-physics inference.
            first_space = model.spaces[model.assignment[0]]
            name = next(k for k in first_space.definitions
                        if first_space.matrix(k) == sp.diag(0, 1))
            products = self.call("measure", experiment_id=result["experiment_id"], kind="products", qs=[1, 2],
                products=[{"operators": [{"factor_index": 0, "operator": name},
                                         {"factor_index": 2, "operator": name}], "connected_split": 1}],
                memory_bytes=2**30, reason="An explicitly ordered nonlocal density product.")
        self.assertEqual(local["status"], "computed")
        values = json.loads(session.resources[local["resource"]])
        self.assertEqual(values["spectral_evidence_reference"], result["prefixes"])
        self.assertNotIn("spectral_evidence", values)
        q2 = values["result"]["manifolds"][1]
        self.assertEqual({row["factor_index"] for row in q2["onsite"]}, {0})
        projector = next(row for row in q2["onsite"] if row["operator_index"] == 0)
        self.assertAlmostEqual(projector["mean_over_subspace"], .875, places=11)
        self.assertAlmostEqual(projector["scalar_deviation_norm"], .125, places=11)
        pair = next(row for row in q2["connected_correlations"] if row["operator_indices"] == [1, 1])
        self.assertAlmostEqual(pair["connected"], -1/64, places=11)
        self.assertEqual(products["status"], "computed")
        joint = json.loads(session.resources[products["resource"]])["result"]["products"][0]["prefixes"][1]
        self.assertAlmostEqual(joint["connected_over_subspace"]["real"], pair["connected"], places=11)
        states = json.loads(session.resources[entropy["resource"]])["result"]["regions"][0]["states"]
        self.assertAlmostEqual(states[0]["entropy_nats"], 0, places=11)
        self.assertAlmostEqual(states[1]["entropy_nats"], -.25*math.log(.25)-.75*math.log(.75), places=11)
        self.assertEqual(before, hashlib.sha256(archive.read_bytes()).hexdigest())
        self.call("analyze", observations="Actual finite observations.", limitations="No phase inference.", next_questions="Further sizes.")
        from autotqft.realization.study_handoff import reopen_numerical
        reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened["measurements"]), 3)
        (session.root / "measurements/m9999.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "accounting"):
            reopen_numerical(self.worker.run_root, session.document)

    def test_tee_and_mes_are_retained_measurements_without_another_eigensolve(self):
        import hashlib
        from autotqft.realization import low_energy
        from autotqft.realization.study_handoff import reopen_numerical
        result = self.finite(4)
        session = self.worker.numerical_session
        archive = session.root / result['arrays']['resource']
        original = hashlib.sha256(archive.read_bytes()).hexdigest()
        with patch.object(dense, 'solve', side_effect=AssertionError('No solve during measurement')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No solve during measurement')):
            tee = self.call('measure', experiment_id=result['experiment_id'], kind='tee', qs=[1],
                regions=[[0], [1], [2]], construction='kitaev_preskill', memory_bytes=2**30,
                reason='Check the finite subtraction on this product-state control.')
            mes = self.call('measure', experiment_id=result['experiment_id'], kind='mes', qs=[1], regions=[[0, 1]],
                mes_options={'starts': 4, 'seed': 11}, memory_bytes=2**30,
                reason='Exercise the one-state entanglement objective without inferring topological order.')
        self.assertEqual(tee['status'], 'computed')
        self.assertEqual(mes['status'], 'computed')
        tee_output = json.loads(session.resources[tee['resource']])
        mes_output = json.loads(session.resources[mes['resource']])
        self.assertAlmostEqual(tee_output['result']['states'][0]['gamma_estimate_nats'], 0., places=12)
        self.assertIsNone(tee_output['result']['thermodynamic_gamma'])
        self.assertEqual(mes_output['result']['status'], 'candidate_bases_found')
        self.call('analyze', observations='Finite entanglement quantities computed.',
                  limitations='This one-state, one-size control establishes no topological phase.', next_questions='Larger geometries.')
        self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['measurements']), 2)
        self.assertEqual(original, hashlib.sha256(archive.read_bytes()).hexdigest())

    def test_failed_experiment_does_not_stop_a_later_partial_experiment(self):
        from autotqft.realization.ed_size_controls import open_chain_spectrum
        import contextlib
        import io
        from autotqft.realization import low_energy, matrix_free
        experiment_id = self.call("create_experiment", shape=[3], reason="Retain a failed attempt.")
        stderr = io.StringIO()
        with patch.object(dense, "solve", side_effect=RuntimeError("private numerical cause")), contextlib.redirect_stderr(stderr):
            failed = self.call("run", experiment_id=experiment_id["experiment_id"])
        self.assertEqual(failed["status"], "implementation_failure")
        self.assertIn("RuntimeError: private numerical cause", stderr.getvalue())
        self.assertNotIn("private numerical cause", json.dumps(failed))
        options = {"dense_pilot_max_dimension": 1, "initial_count": 2, "max_count": 4,
                   "memory_bytes": 2**30, "max_iterations": 80, "count_max_sectors": 0}
        experiment_id = self.call("create_experiment", shape=[6], method="matrix_free", low_energy=options,
                         reason="An independent larger finite experiment with an explicit partial method.")
        result = self.call("run", experiment_id=experiment_id["experiment_id"])
        self.assertEqual(result["status"], "computed")
        summary = json.loads(self.worker.numerical_session.resources[result["summary"]["resource"]])
        expected = open_chain_spectrum("fermion_massive", 6)[:len(summary["energies"])]
        np.testing.assert_allclose(summary["energies"], expected, atol=1e-8, rtol=0)
        self.assertEqual(summary["quality"]["coverage"], "unresolved")
        with patch.object(low_energy, "solve_iterative", side_effect=AssertionError("Loading must not solve")), \
             patch.object(matrix_free, "compile_hamiltonian", side_effect=AssertionError("Loading must not compile H")), \
             patch.object(low_energy, "validate_pairs", side_effect=AssertionError("Reuse producer pair checks")), \
             patch.object(numerical.spectral_window, "screen", side_effect=AssertionError("Reuse producer spectral evidence")):
            observed = self.call("measure", experiment_id=experiment_id["experiment_id"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                                 memory_bytes=2**30, reason="Measure the returned frame with explicit uncertainty.")
            entropy = self.call("measure", experiment_id=experiment_id["experiment_id"], kind="entanglement", qs=[1], regions=[[0]],
                                memory_bytes=2**30, reason="A second independent observation reuses the same evidence.")
        self.assertEqual(observed["status"], "computed")
        self.assertEqual(entropy["status"], "computed")
        session = self.worker.numerical_session
        reference = json.loads(session.resources[observed["resource"]])["spectral_evidence_reference"]
        self.assertEqual(reference, result["prefixes"])
        self.assertEqual(reference, json.loads(session.resources[entropy["resource"]])["spectral_evidence_reference"])
        self.assertIsNone(json.loads(session.resources[reference["resource"]])["ground_state_degeneracy"])

    def test_measurement_references_bind_the_original_plan_and_preserve_legacy_payloads(self):
        from autotqft.realization.study_handoff import read_file
        first, second = self.finite(2), self.finite(3)
        measured = self.call("measure", experiment_id=first["experiment_id"], kind="local", qs=[1],
                             factor_indices=[0], pairs=[], memory_bytes=2**30,
                             reason="Reference and historical-reading control.")
        session = self.worker.numerical_session
        original = json.loads(session.resources[measured["resource"]])

        def check(value):
            # Rebind only the measurement to test semantic joins independently
            # of the ordinary byte check; original run/spectral files stay fixed.
            ledger = deepcopy(session.ledger)
            ledger["measurements"] = [{"resource": measured["resource"], **numerical.binding(numerical.encoded(value))}]
            def read(ref):
                if ref["resource"] == measured["resource"]:
                    return value
                return json.loads(read_file(session.root, ref["resource"], ref))
            numerical.read_derived(None, ledger, read, ledger["input_bindings"])

        check(original)
        wrong = deepcopy(original)
        wrong["spectral_evidence_reference"] = second["prefixes"]
        with self.assertRaisesRegex(ValueError, "spectral evidence reference"):
            check(wrong)
        wrong = deepcopy(original)
        wrong["request"]["plan"] = second["experiment_id"]
        with self.assertRaisesRegex(ValueError, "source experiment"):
            check(wrong)
        legacy = deepcopy(original)
        reference = legacy.pop("spectral_evidence_reference")
        legacy["spectral_evidence"] = json.loads(session.resources[reference["resource"]])
        with patch.object(numerical.spectral_window, "screen", side_effect=AssertionError("Preserve historical evidence")):
            check(legacy)
        with self.assertRaisesRegex(ValueError, "spectral evidence reference"):
            check({**original, "spectral_evidence": legacy["spectral_evidence"]})
        missing = deepcopy(original)
        del missing["spectral_evidence_reference"]
        with self.assertRaisesRegex(ValueError, "missing.*spectral evidence"):
            check(missing)
        path = session.root / reference["resource"]
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            check(original)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing research artifact"):
            check(original)

    def test_parity_mixed_degenerate_columns_are_retained_with_diagnostic_only_entropy(self):
        import hashlib
        from autotqft.realization import low_energy
        from autotqft.realization.study_handoff import reopen_numerical
        document = json.loads(self.source.read_bytes())
        for term in document["terms"]:
            term["coefficient"] = 0
        source = self.root / "zero-model.json"
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root / "zero-task", self.policy)
        self.worker = Worker(self.root / "zero-run", "numerical-study", numerical_task=self.root / "zero-task")
        # A legitimate full orthonormal eigenbasis of H=0. Supply it at the
        # native solver boundary, before validation and immutable archiving.
        frame = np.eye(8, dtype=np.float64)[:, [0, 7, 1, 2, 3, 4, 5, 6]]
        rotation = np.array([[.8, .6], [.6, -.8]], dtype=np.float64)
        frame[:, :2] = frame[:, :2] @ rotation
        expected = -.64*np.log(.64)-.36*np.log(.36)
        with patch.object(dense.np.linalg, "eigh", return_value=(np.zeros(8, np.float64), frame)):
            result = self.finite(3)
        self.assertEqual(result["status"], "computed")
        session = self.worker.numerical_session
        archive = session.root / result["arrays"]["resource"]
        before = hashlib.sha256(archive.read_bytes()).hexdigest()
        with patch.object(dense, "solve", side_effect=AssertionError("No solve during measurement")), \
             patch.object(low_energy, "solve_iterative", side_effect=AssertionError("No solve during measurement")):
            entropy = self.call("measure", experiment_id=result["experiment_id"], kind="entanglement", qs=[3],
                                regions=[[0, 2], [1]], memory_bytes=2**30,
                                reason="Retain unresolved parity without altering degenerate solver columns.")
            payload = session.resources[entropy["resource"]]
            measured = json.loads(payload)["result"]
            self.assertEqual(measured["parity_mixed_state_indices"], [1, 2])
            self.assertEqual(measured["physical_entropy_state_indices"], [3])
            for row in measured["regions"][0]["states"][:2]:
                self.assertIsNone(row["entropy_nats"])
                self.assertEqual(row["status"], "diagnostic_only_parity_mixed")
                self.assertAlmostEqual(row["schmidt_diagnostic"]["entropy_nats"], expected)
            compared = self.call('compare_measurements',
                samples=[{'measurement': entropy['resource'], 'state_index': 1, 'region_index': i} for i in (0, 1)],
                quantity='entropy_nats', comparison='region',
                correspondence='Two cuts of the same pure parity-unresolved solver column.',
                reason='Do not lose a nonzero diagnostic or turn it into a physical entropy.')
            comparison = json.loads(session.resources[compared['resource']])['result']
            for point in comparison['families'][0]['points']:
                self.assertIsNone(point['value_nats'])
                self.assertEqual(point['status'], 'diagnostic_only_parity_mixed')
                self.assertAlmostEqual(point['diagnostic_value_nats'], expected)
                self.assertEqual(point['diagnostic_source'], 'schmidt_diagnostic')
            self.assertFalse(comparison['families'][0]['complete_selected_values'])
            self.assertIsNone(comparison['families'][0]['observed_spread_nats'])
            renyi = self.call('compare_measurements',
                samples=[{'measurement': entropy['resource'], 'state_index': 1, 'region_index': i} for i in (0, 1)],
                quantity='renyi2_nats', comparison='region',
                correspondence='Same parity-unresolved pure column and physical cuts.',
                reason='Renyi-2 remains diagnostic until physical parity is resolved.')
            for point in json.loads(session.resources[renyi['resource']])['result']['families'][0]['points']:
                self.assertIsNone(point['value_nats'])
                self.assertEqual(point['status'], 'diagnostic_only_parity_mixed')
                self.assertAlmostEqual(point['diagnostic_value_nats'], -np.log(.64**2+.36**2))
            visible = self.call('read', resource=compared['resource'],
                json_path=['result', 'families', 0, 'points', 0, 'diagnostic_value_nats'])
            self.assertAlmostEqual(json.loads(visible['text']), expected)
            resolved = self.call('measure', experiment_id=result['experiment_id'], kind='entanglement', qs=[2],
                regions=[[0, 2]], state_coefficients={
                    'real': rotation.tolist(),
                    'imaginary': np.zeros((2, 2)).tolist()}, memory_bytes=2**30,
                reason='Explicitly recover the two parity eigenstates within the retained degenerate span.')
            self.assertEqual(resolved['status'], 'computed')
            selected = json.loads(session.resources[resolved['resource']])
            self.assertEqual(selected['state_selection']['source_count'], 2)
            self.assertEqual(selected['result']['physical_entropy_state_indices'], [1, 2])
            self.assertEqual(selected['result']['parity_mixed_state_indices'], [])
            for row in selected['result']['regions'][0]['states']:
                self.assertAlmostEqual(row['entropy_nats'], 0)
            self.call("analyze", observations="The full zero spectrum is retained; two columns mix parity.",
                      limitations="Mathematical Schmidt data are diagnostic only.", next_questions="Resolve physical sectors explicitly.")
            reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened["measurements"]), 2)
        self.assertEqual(payload, (session.root / entropy["resource"]).read_bytes())
        self.assertEqual(before, hashlib.sha256(archive.read_bytes()).hexdigest())
        with np.load(archive, allow_pickle=False) as arrays:
            np.testing.assert_array_equal(arrays["states"], frame)

    def test_fitting_is_explicit_and_inspection_never_repeats_it(self):
        from autotqft.realization import finite_size
        experiment_ids = [self.finite(size)["experiment_id"] for size in (4, 2, 3)]
        assumptions = {"coordinates": [{"shape": [size], "length": size+1} for size in (4, 2, 3)],
                       "models": [{"id": "declared", "powers": [], "remainder_amplitude": 10, "remainder_power": 1}],
                       "drop_smallest": [0], "minimum_points": 2}
        with patch.object(finite_size, "assess", wraps=finite_size.assess) as assess:
            result = self.call("compare_sizes", experiment_ids=experiment_ids, qs=[1, 2], finite_size=assumptions,
                               reason="An explicit conditional analysis, not an assumed scaling law.")
            self.assertEqual(assess.call_count, 1)
            self.call("guide")
            self.call("guide")
            self.call("analyze", observations="Declared conditional size analysis.", limitations="The asymptotic model remains an assumption.", next_questions="Test another model.")
            self.assertEqual(assess.call_count, 1)
        self.assertEqual(result["scaling_assessment"], "conditional_on_declared_models_and_geometry")


class IndependentResearchTest(unittest.TestCase):
    def test_size_series_combines_charge_spectrum_and_momentum_union(self):
        from autotqft.realization.translation_sectors_test import periodic_model
        from autotqft.realization import low_energy, matrix_free
        from autotqft.realization.study_handoff import blind_history
        document, _ = periodic_model('spinless_fermion', (4,), complex_hopping=True)
        document['domains']['bond'] = {'members': ['a', 'b'], 'patterns': [{'id': 'neighbor', 'members': {
            'a': {'offset': [0], 'basis': 'q'}, 'b': {'offset': [1], 'basis': 'q'}}}]}
        self.source.write_bytes(numerical.encoded(document))
        worker = self.worker(max_dimension=64, max_cells=6, max_runs=8, memory_bytes=2**30)
        charges = lambda n: [{'kind': 'sum', 'local_values': [[0, 1]]*n}]
        small = self.call(worker, 'create_experiment', shape=[4],
            sector={'charges': charges(4), 'label': [2]}, reason='Complete the smaller half-filled spectrum.')['experiment_id']
        self.assertEqual(self.call(worker, 'run', experiment_id=small)['status'], 'computed')
        blocks = []
        for k in range(6):
            key = self.call(worker, 'create_experiment', shape=[6], sector={'charges': charges(6), 'label': [3],
                'translation': {'axes': [0], 'momenta': [k]}}, reason='Resolve the larger spectrum in momentum blocks.')['experiment_id']
            self.assertEqual(self.call(worker, 'run', experiment_id=key)['status'], 'computed')
            blocks.append(key)
        complete = self.call(worker, 'compare_sectors', experiment_ids=blocks, qs=[1, 3], charge_label=[3],
            memory_bytes=2**30, reason='Account for every momentum at the larger size.')['resource']
        partial = self.call(worker, 'compare_sectors', experiment_ids=blocks[:-1], qs=[1, 3], charge_label=[3],
            memory_bytes=2**30, reason='Keep the missing-momentum control distinct.')['resource']
        spectra = {}
        for n, key in ((4, small), (6, blocks[0])):
            reference = low_energy.solve_sector_dense(numerical.experiment(worker.numerical_session, key).document,
                sector={'charges': charges(n), 'label': [n//2]}, memory_bytes=2**30)
            spectra[n] = reference.energies
        options = dict(qs=[1, 3], sector_sequence='Half filling with every momentum at each size.',
                       reason='Compare one physical spectral domain despite different solver decompositions.')
        with patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('Do not solve to compare spectra')), \
             patch('numpy.load', side_effect=AssertionError('Spectral comparison needs no vectors')):
            ref = self.call(worker, 'compare_sizes', experiment_ids=[small], sector_analyses=[complete], **options)
            retained = json.loads(worker.numerical_session.resources[ref['resource']])
            for series in retained['result']['series']:
                self.assertEqual(len(series['points']), 2)
                for point in series['points']:
                    e, q = spectra[point['shape'][0]], series['q']
                    self.assertAlmostEqual(point['splitting'], e[q-1]-e[0], places=11)
                    self.assertAlmostEqual(point['exterior_gap'], e[q]-e[q-1], places=11)
            self.assertEqual(retained['source_sector_analyses'][0]['resource'], complete)
            self.assertEqual(retained['result']['scaling_assessment'], 'not_performed')
            control = self.call(worker, 'compare_sizes', experiment_ids=[small], sector_analyses=[partial], **options)
            incomplete = json.loads(worker.numerical_session.resources[control['resource']])['result']
            for series in incomplete['series']:
                for point in series['points']:
                    if point['shape'] == [6]:
                        self.assertFalse(point['gap_assessment'].get('lowest_indices_checked', False))
            self.assertIsNone(incomplete['bulk_gap'])
            reopened = self.freeze(worker)
        session = worker.numerical_session
        numerical.prepare_task(self.source, self.root/'mixed-size-input', session.policy,
            history=blind_history(reopened, session.document), history_run=worker.run_root)
        continued = Worker(self.root/'mixed-size-run', 'numerical-study', numerical_task=self.root/'mixed-size-input')
        prefix = 'history/s0001/'
        with patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('History reuses original spectra')):
            ref = self.call(continued, 'compare_sizes', experiment_ids=[prefix+small],
                sector_analyses=[prefix+complete], **options)
            value = json.loads(continued.numerical_session.resources[ref['resource']])
            self.assertEqual([p['shape'] for p in value['result']['series'][0]['points']], [[4], [6]])
            with self.assertRaisesRegex((ValueError, WorkerRefused), 'distinct instances'):
                self.call(continued, 'compare_sizes', experiment_ids=[prefix+blocks[0]],
                    sector_analyses=[prefix+complete], **options)
            self.freeze(continued)

    def test_joint_sector_size_analysis_reuses_global_prefixes_and_history(self):
        from autotqft.realization.translation_sectors_test import periodic_model
        from autotqft.realization import low_energy, matrix_free
        from autotqft.realization.study_handoff import blind_history
        document, _ = periodic_model('spinless_fermion', (4,), complex_hopping=True)
        document['domains']['bond'] = {'members': ['a', 'b'], 'patterns': [{'id': 'neighbor', 'members': {
            'a': {'offset': [0], 'basis': 'q'}, 'b': {'offset': [1], 'basis': 'q'}}}]}
        self.source.write_bytes(numerical.encoded(document))
        worker = self.worker(max_dimension=20, max_cells=6, max_runs=10, memory_bytes=2**30)
        anchors, unions, spectra = [], {}, {}
        for n in (4, 6):
            experiment_ids = []
            charges = [{'kind': 'sum', 'local_values': [[0, 1]]*n}]
            for k in range(n):
                p = self.call(worker, 'create_experiment', shape=[n], sector={'charges': charges, 'label': [n//2],
                    'translation': {'axes': [0], 'momenta': [k]}}, reason='Complete one momentum partition at fixed half filling.')['experiment_id']
                self.assertEqual(self.call(worker, 'run', experiment_id=p)['status'], 'computed')
                experiment_ids.append(p)
            ref = self.call(worker, 'compare_sectors', experiment_ids=experiment_ids, qs=[1, 3], charge_label=[n//2],
                memory_bytes=2**30, reason='Retain selected global prefixes, including a nonconsecutive q.')
            anchors.append(experiment_ids[0]); unions[experiment_ids[0]] = ref['resource']
            reference = low_energy.solve_sector_dense(numerical.experiment(worker.numerical_session, experiment_ids[0]).document,
                sector={'charges': charges, 'label': [n//2]}, memory_bytes=2**30)
            spectra[n] = reference.energies
        with patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No H or ED for size analysis')), \
             patch('numpy.load', side_effect=AssertionError('No state loads for size analysis')):
            ref = self.call(worker, 'compare_sizes', sector_analyses=list(unions.values()), qs=[1, 2, 3],
                sector_sequence='N=L/2 at both sizes, with all ordinary momenta included.',
                reason='Analyze the same physical finite bands across complete momentum unions.')
            value = json.loads(worker.numerical_session.resources[ref['resource']])['result']
            for row in value['series']:
                if row['q'] == 2:
                    self.assertEqual(row['points'], [])
                    self.assertTrue(all(p['reason'] == 'prefix_assessment_not_retained' for p in row['missing_points']))
                    continue
                self.assertEqual(len(row['points']), 2)
                for p in row['points']:
                    e, q = spectra[p['shape'][0]], row['q']
                    self.assertAlmostEqual(p['splitting'], e[q-1]-e[0], places=11)
                    self.assertAlmostEqual(p['exterior_gap'], e[q]-e[q-1], places=11)
                    self.assertTrue(p['gap_assessment']['lowest_indices_checked'])
                    self.assertEqual(p['prefix_basis'], 'compared_sector_union')
            self.assertIsNone(value['topological_GSD'])
            reopened = self.freeze(worker)
        session = worker.numerical_session
        numerical.prepare_task(self.source, self.root/'union-size-input', session.policy,
            history=blind_history(reopened, session.document), history_run=worker.run_root)
        continued = Worker(self.root/'union-size-run', 'numerical-study', numerical_task=self.root/'union-size-input')
        with patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('Historical union analysis needs no H')):
            prefix = 'history/s0001/'
            ref = self.call(continued, 'compare_sizes',
                sector_analyses=[prefix+r for r in unions.values()], qs=[1, 3],
                reason='Reuse bound momentum-union spectra in a later research context.')
            self.assertEqual(ref['status'], 'raw_series_available')
            with self.assertRaises((ValueError, WorkerRefused)):
                self.call(continued, 'compare_sizes',
                    sector_analyses=[prefix+unions[anchors[0]] for p in anchors],
                    reason='A comparison cannot substitute a different physical size.')
            self.freeze(continued)

    def test_joint_momentum_plans_union_measurements_and_immutable_reopen(self):
        from autotqft.realization.translation_sectors_test import periodic_model
        from autotqft.realization import low_energy
        document, charges = periodic_model('spinless_fermion', (6,), complex_hopping=True)
        self.source.write_bytes(numerical.encoded(document))
        worker = self.worker(max_dimension=10, max_cells=6, max_runs=6, memory_bytes=2**30)
        experiment_ids = []
        for k in range(6):
            selection = {'charges': charges, 'label': [3], 'translation': {'axes': [0], 'momenta': [k]}}
            experiment_id = self.call(worker, 'create_experiment', sector=selection, reason='Resolve all momentum sectors at explicit fixed filling.')
            self.assertEqual(experiment_id['availability'], 'ready', experiment_id)
            result = self.call(worker, 'run', experiment_id=experiment_id['experiment_id'])
            self.assertEqual(result['status'], 'computed', result)
            experiment_ids.append(experiment_id['experiment_id'])
        compared = self.call(worker, 'compare_sectors', experiment_ids=experiment_ids, charge_label=[3], qs=[1, 3, 20], memory_bytes=2**30,
                             reason='Determine the whole fixed-filling spectrum without assuming a ground momentum.')
        self.assertEqual(compared['status'], 'complete_finite_spectrum')
        combined = json.loads(worker.numerical_session.resources[compared['resource']])['result']
        self.assertEqual((combined['full_dimension'], combined['physical_full_dimension']), (20, 64))
        measured = self.call(worker, 'measure', experiment_id=experiment_ids[1], kind='entanglement', qs=[1], regions=[[0, 2, 5]],
                             memory_bytes=2**30, reason='Measure in physical product coordinates after character-basis ED.')
        self.assertEqual(measured['status'], 'computed', measured)
        union = self.call(worker, 'measure', sector_analysis=compared['resource'],
            kind='entanglement', qs=[1, 3, 20], regions=[[0, 2, 5]], memory_bytes=2**30,
            reason='Measure the complete low-energy span across distinct momentum blocks.')
        self.assertEqual(union['status'], 'computed', union)
        raw = json.loads(worker.numerical_session.resources[union['resource']])
        self.assertEqual(len(raw['source_sectors']), 6)
        self.assertEqual(raw['source_sector_analysis']['resource'], compared['resource'])
        params = raw['request']
        restored = numerical._sector_measurement_frame(
            numerical._sector_measurement_source(params, worker.numerical_session), worker.numerical_session, 2**30)
        reference = low_energy.solve_sector_dense(document, sector={'charges': charges, 'label': [3]}, memory_bytes=2**30)
        np.testing.assert_array_equal(restored.physical_indices, reference.physical_indices)
        np.testing.assert_allclose(restored.energies, reference.energies, atol=1e-12)
        # Only complete energy clusters define a unique spectral subspace.
        # q=3 in this free-fermion control cuts a degenerate excited shell.
        ends = np.r_[np.flatnonzero(np.diff(reference.energies) > 1e-10)+1, len(reference.energies)]
        for q in ends:
            np.testing.assert_allclose(restored.states[:, :q]@restored.states[:, :q].conj().T,
                                      reference.states[:, :q]@reference.states[:, :q].conj().T, atol=1e-11)
        with patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('No ED on completed-study reopen')):
            reopened = self.freeze(worker)
        self.assertEqual(len(reopened['runs']), 6)
        from autotqft.realization.study_handoff import blind_history
        history = blind_history(reopened, worker.numerical_session.document)
        next_task = self.root/'joint-history-task'
        numerical.prepare_task(self.source, next_task, {'max_dimension': 10, 'max_cells': 6, 'max_runs': 0,
            'quality_tolerance': 1e-9, 'memory_bytes': 2**30}, history=history, history_run=worker.run_root)
        continued = Worker(self.root/'joint-history-run', 'numerical-study', numerical_task=next_task)
        with patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('Historical union reuses states')):
            repeat = self.call(continued, 'measure',
                sector_analysis='history/s0001/'+compared['resource'], kind='entanglement',
                qs=[1, 3, 20], regions=[[0, 2, 5]], memory_bytes=2**30,
                reason='Reuse the original cross-sector physical span and its unchanged coverage.')
            self.assertEqual(repeat['status'], 'computed', repeat)
            self.freeze(continued)

    def test_shape_contrast_reads_retained_results_without_solving_or_fitting(self):
        from autotqft.realization import finite_size, low_energy
        worker = self.worker(max_cells=4, max_runs=2)
        experiment_ids = [self.call(worker, 'create_experiment', shape=shape, reason='Compare geometry at fixed cell count.')['experiment_id']
                 for shape in ([1, 2], [2, 1], [2, 2])]
        for experiment_id in experiment_ids[:2]:
            self.assertEqual(self.call(worker, 'run', experiment_id=experiment_id)['status'], 'computed')
        session = worker.numerical_session
        original = {key: bytes(value) for key, value in session.resources.items()}
        with patch.object(dense, 'solve', side_effect=AssertionError('No new eigensolve for analysis')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No iterative solve for analysis')), \
             patch.object(finite_size, 'assess', side_effect=AssertionError('Shape contrast is not a fit')):
            ref = self.call(worker, 'compare_sizes', experiment_ids=experiment_ids, qs=[1, 2],
                            reason='Distinguish shape dependence from size growth; retain the unavailable size.')
            result = json.loads(session.resources[ref['resource']])['result']
            contrast, = [r for r in result['manifold_changes'] if r.get('comparison_kind') == 'shape_contrast']
            self.assertEqual(contrast['requested_shapes'], [[1, 2], [2, 1]])
            self.assertEqual([r['q'] for r in contrast['series']], [1, 2])
            self.assertEqual(result['size_coverage'], 'incomplete')
            self.assertEqual(result['scaling_assessment'], 'not_performed')
            self.assertIsNone(result['bulk_gap'])
            self.assertIsNone(result['topological_GSD'])
            self.freeze(worker)
        self.assertTrue(all(session.resources[key] == value for key, value in original.items()))

    def test_sector_mapping_and_endpoint_preserve_physical_leakage_and_source_bytes(self):
        from autotqft.realization import observables as obs
        worker = self.worker(memory_bytes=2**30)
        charges = [{'kind': 'sum', 'local_values': [[0, 1], [0, 0]]}]
        p = self.call(worker, 'create_experiment', shape=[1, 1], sector={'charges': charges, 'label': [0]},
            reason='An invariant Hamiltonian sector need not be invariant under a supplied physical action.')['experiment_id']
        run = self.call(worker, 'run', experiment_id=p)
        session = worker.numerical_session
        before = (session.root/run['arrays']['resource']).read_bytes()
        options = dict(experiment_id=p, qs=[2], action=[{'factor_permutation': [1, 0]}],
            mapping_class='declared spatial exchange', cycle_action=[[0, -1], [1, 0]],
            framing='Protocol control only; no torus modular interpretation.', memory_bytes=2**30,
            reason='Measure the complete image, including amplitudes outside the selected sector.')
        measured = self.call(worker, 'measure', kind='mapping_class', **options)
        value = json.loads(session.resources[measured['resource']])['result']
        self.assertEqual(value['status'], 'failed_subspace_checks')
        self.assertAlmostEqual(value['leakage_frobenius'], 1.)
        transported = self.call(worker, 'measure', kind='transport', path_experiment_ids=[p, p], **options)
        value = json.loads(session.resources[transported['resource']])['result']
        self.assertEqual(value['status'], 'unresolved_singular_link')
        self.assertAlmostEqual(value['endpoint_leakage_frobenius'], 1.)
        self.assertEqual(before, (session.root/run['arrays']['resource']).read_bytes())

    def test_sector_comparison_keeps_pending_sources_and_refuses_different_hamiltonians(self):
        from autotqft.realization.conserved_sectors_test import model_for
        document, charges = model_for('spinless_fermion')
        document['instance']['parameters'] = {'coupling': 1}
        document['terms'][0]['coefficient'] = {'parameter': 'coupling'}
        self.source.write_bytes(numerical.encoded(document))
        worker = self.worker(max_dimension=8, memory_bytes=2**30, max_runs=1)
        def experiment_id(label, value):
            return self.call(worker, 'create_experiment', parameters={'p0': value},
                sector={'charges': charges, 'label': [label]}, reason='Keep an explicit sector and coupling.')['experiment_id']
        first = experiment_id(1, 1)
        self.call(worker, 'run', experiment_id=first)
        changed = experiment_id(2, 2)
        with self.assertRaisesRegex(WorkerRefused, 'identical physical Hamiltonian'):
            self.call(worker, 'compare_sectors', experiment_ids=[first, changed], qs=[1], memory_bytes=2**30,
                      reason='Different physical problems must not be merged.')
        pending = experiment_id(2, 1)
        result = self.call(worker, 'compare_sectors', experiment_ids=[first, pending], qs=[1, 3, 8], memory_bytes=2**30,
                           reason='Retain the uncomputed plan in the global coverage gap.')
        self.assertEqual(result['unresolved_dimension'], 5)
        duplicate = experiment_id(1, 1)
        with self.assertRaisesRegex(WorkerRefused, 'distinct nonempty charge'):
            self.call(worker, 'compare_sectors', experiment_ids=[first, duplicate], qs=[1], memory_bytes=2**30,
                      reason='Two copies of one sector must not double its dimension.')
        reopened = self.freeze(worker)
        self.assertEqual(len(reopened['sector_analyses']), 1)

    def test_sector_comparison_joins_original_frames_without_solvers_or_state_loads(self):
        from autotqft.realization.conserved_sectors_test import model_for
        from autotqft.realization import dense_reference, low_energy, matrix_free
        from autotqft.realization.numerical_jobs_test import blind_history
        document, charges = model_for('spinless_fermion', complex_hopping=True)
        self.source.write_bytes(numerical.encoded(document))
        worker = self.worker(max_dimension=8, memory_bytes=2**30, max_runs=4)
        selected = []
        for label in range(4):
            experiment_id = self.call(worker, 'create_experiment', sector={'charges': charges, 'label': [label]},
                             reason='Complete disjoint charge blocks of the same physical Hamiltonian.')['experiment_id']
            selected.append(experiment_id)
            self.call(worker, 'run', experiment_id=experiment_id)
        session = worker.numerical_session
        reference = dense_reference.solve(session.document, max_dimension=8, tolerance=1e-9)
        with patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('No new ED')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No new ED')), \
             patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No H compilation')), \
             patch('numpy.load', side_effect=AssertionError('No state array loading')):
            missing = self.call(worker, 'compare_sectors', experiment_ids=selected[1:], qs=[1, 2], memory_bytes=2**30,
                                reason='Preserve the omitted vacuum sector instead of assuming its position.')
            self.assertFalse(missing['lowest_indices_checked'])
            result = self.call(worker, 'compare_sectors', experiment_ids=selected, qs=[1, 2, 3, 8], memory_bytes=2**30,
                               reason='Check unrestricted ordering after all nonempty sectors are complete.')
            self.assertTrue(result['lowest_indices_checked'])
            value = json.loads(session.resources[result['resource']])['result']
            np.testing.assert_allclose([r['energy'] for r in value['levels']], reference.energies, atol=1e-13)
            reopened = self.freeze(worker)
            numerical.validate_history(blind_history(reopened, session.document), session.document)
        self.assertEqual(len(reopened['sector_analyses']), 2)
        numerical.prepare_task(self.source, self.root/'sector-followup-input', session.policy,
            history=blind_history(reopened, session.document), history_run=worker.run_root)
        followup = Worker(self.root/'sector-followup', 'numerical-study', numerical_task=self.root/'sector-followup-input')
        with patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('Historical sector comparison must not compile H')), \
             patch('numpy.load', side_effect=AssertionError('Historical sector comparison must not load states')):
            missing = self.call(followup, 'compare_sectors', experiment_ids=['history/s0001/'+p for p in selected[1:]],
                qs=[1, 2], memory_bytes=2**30, reason='The same omitted historical sector remains missing.')
            self.assertFalse(missing['lowest_indices_checked'])
            complete = self.call(followup, 'compare_sectors', experiment_ids=['history/s0001/'+p for p in selected],
                qs=[1, 2], memory_bytes=2**30, reason='Combine the same complete historical sectors.')
            self.assertTrue(complete['lowest_indices_checked'])
            self.assertEqual(self.freeze(followup)['attempts'], [])
        # Rebinding the observation cannot hide a dropped original spectrum.
        ledger = deepcopy(session.ledger)
        raw = json.loads(session.resources[result['resource']])
        raw['source_spectra'].pop()
        replacement = numerical.encoded(raw)
        ref = {'resource': result['resource'], **numerical.binding(replacement)}
        ledger['sector_analyses'][-1] = ref
        def read(reference):
            return json.loads(replacement if reference['resource'] == ref['resource'] else session.resources[reference['resource']])
        with self.assertRaisesRegex(ValueError, 'original experiment or spectral source'):
            numerical.read_derived(None, ledger, read, session.ledger['input_bindings'])

    def test_sector_plan_measurement_and_reopen_keep_the_physical_denominator(self):
        from autotqft.realization.conserved_sectors_test import model_for
        from autotqft.realization import low_energy, low_energy_run, observables
        document, charges = model_for('spinless_fermion', complex_hopping=True)
        self.source.write_bytes(numerical.encoded(document))
        worker = self.worker(max_dimension=3, memory_bytes=2**30)
        selection = {'charges': charges, 'label': [1]}
        experiment_id = self.call(worker, 'create_experiment', sector=selection, reason='Solve the explicitly selected one-particle sector.')
        self.assertEqual(experiment_id['availability'], 'ready')
        self.assertEqual((experiment_id['dimension'], experiment_id['full_dimension']), (3, 8))
        result = self.call(worker, 'run', experiment_id=experiment_id['experiment_id'])
        self.assertEqual(result['status'], 'computed')
        session = worker.numerical_session
        frame = numerical.retained_frame(session, experiment_id['experiment_id'], 2**30)
        self.assertEqual(frame.states.shape, (3, 3))
        self.assertEqual(len(frame.physical_indices), 3)
        from autotqft.realization.conserved_sectors import lift
        from types import SimpleNamespace
        full = SimpleNamespace(model=frame.model, states=lift(frame.states, frame.physical_indices, 8),
                               energies=frame.energies, quality=frame.quality)
        space = frame.model.spaces[frame.model.assignment[0]]
        names = {tuple(space.matrix(name)): name for name in space.definitions}
        creation, annihilation = names[(0, 0, 1, 0)], names[(0, 1, 0, 0)]
        requests = [('entanglement', {'regions': [[0, 2]]}), ('local', {'factor_indices': [0], 'pairs': [[0, 2]]}),
                    ('local_regions', {'regions': [[0, 2]]}),
                    ('products', {'products': [{'operators': [{'factor_index': 0, 'operator': creation},
                        {'factor_index': 2, 'operator': annihilation}], 'connected_split': 1}]})]
        for kind, options in requests:
            measured = self.call(worker, 'measure', experiment_id=experiment_id['experiment_id'], kind=kind, qs=[1, 3],
                memory_bytes=2**30, reason='Check physical observables without a full-state lift.', **options)
            self.assertEqual(measured['status'], 'computed', kind)
            actual = json.loads(session.resources[measured['resource']])['result']
            estimator = {'local': observables.local_diagnostics, 'local_regions': observables.region_distinguishability, 'entanglement': observables.ordinary_entanglement,
                         'products': observables.product_diagnostics}[kind]
            expected = estimator(full, [1, 3], memory_bytes=2**30, **options)
            if kind == 'entanglement':
                for a, b in zip(actual['regions'][0]['states'], expected['regions'][0]['states']):
                    self.assertAlmostEqual(a['entropy_nats'], b['entropy_nats'], places=12)
            elif kind == 'local':
                for a, b in zip(actual['manifolds'], expected['manifolds']):
                    self.assertAlmostEqual(a['maximum_onsite_scalar_deviation'], b['maximum_onsite_scalar_deviation'], places=12)
            elif kind == 'local_regions':
                np.testing.assert_allclose([r['all_unit_norm_local_operators_upper_estimate'] for r in actual['regions']],
                                           [r['all_unit_norm_local_operators_upper_estimate'] for r in expected['regions']], atol=1e-13)
            else:
                for a, b in zip(actual['products'][0]['prefixes'], expected['products'][0]['prefixes']):
                    np.testing.assert_allclose(observables.matrix_from_record(a['projected_matrix']),
                                               observables.matrix_from_record(b['projected_matrix']), atol=1e-13)
        with patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No solve on reopen')), \
             patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('No solve on reopen')):
            reopened = self.freeze(worker)
            from autotqft.realization import research_report
            report = research_report.numerical_report(worker.run_root, base=self.root)
            self.assertIn('complete selected sector; global ordering not asserted here', report)
        self.assertEqual(len(reopened['measurements']), 4)
        prefixes = json.loads(session.resources[result['prefixes']['resource']])
        self.assertTrue(prefixes['sector_lowest_indices_checked'])
        self.assertFalse(prefixes['lowest_indices_checked'])
        self.assertEqual(prefixes['coverage'], 'unresolved')
        from copy import deepcopy
        wrong = deepcopy(session.experiments[experiment_id['experiment_id']][1])
        wrong['sector']['label'] = [2]
        wrong['solver_options']['sector']['label'] = [2]
        with self.assertRaisesRegex(ValueError, 'planned conserved sector'):
            numerical.read_result(session.runs[experiment_id['experiment_id']],
                lambda ref: None if ref['resource'].endswith('.npz') else json.loads(session.resources[ref['resource']]),
                frame.model.document, wrong)

    def setUp(self):
        from autotqft.realization.observables_test import two_spins
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(numerical.encoded(two_spins()))

    def worker(self, **limits):
        policy = {"max_dimension": 16, "max_cells": 1, "max_runs": 2, "quality_tolerance": 1e-9, **limits}
        numerical.prepare_task(self.source, self.root / "task", policy)
        return Worker(self.root / "run", "numerical-study", numerical_task=self.root / "task")

    def call(self, worker, verb, **args):
        result = worker.dispatch("numerical-study." + verb, args)
        worker.checkpoint()
        return result

    def freeze(self, worker):
        from autotqft.realization.study_handoff import reopen_numerical
        self.call(worker, "analyze", observations="Computed spectra and missing requested sizes are retained.",
                  limitations="The size series is incomplete; no bulk conclusion.", next_questions="Select a feasible follow-up experiment.")
        return reopen_numerical(worker.run_root, worker.numerical_session.document)

    def test_retired_policy_cannot_silently_change_meaning_in_a_new_task(self):
        policy = {**POLICY, "first_round": {"version": 1, "multiplet_ratio_max": .1, "max_probe_elements": 1000000}}
        with self.assertRaisesRegex(ValueError, "retired"):
            numerical.prepare_task(self.source, self.root / "task", policy)
        self.assertFalse((self.root / "task").exists())
        import subprocess, sys
        command = [sys.executable, "-B", "-m", "autotqft.realization.numerical_program", "--model", str(self.source),
                   "--output", str(self.root / "task"), "--max-dimension", "16", "--max-cells", "1", "--max-runs", "1",
                   "--quality-tolerance", "1e-9", "--first-round"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unrecognized arguments", result.stderr)
        self.assertFalse((self.root / "task").exists())

    def test_unavailable_declared_size_preserves_fss_and_does_not_block_freezing(self):
        from autotqft.realization import finite_size
        from autotqft.realization.numerical_jobs_test import blind_history
        worker = self.worker()
        first = self.call(worker, "create_experiment", shape=[1, 1], reason="Finite control.")
        self.call(worker, "run", experiment_id=first["experiment_id"])
        normalizer = numerical.prepare_numerical_input
        def checked(document):
            self.assertEqual(document["instance"]["shape"], [1, 1])
            return normalizer(document)
        with patch.object(numerical, "prepare_numerical_input", side_effect=checked):
            missing = self.call(worker, "create_experiment", shape=[1, 2], reason="Keep the requested next size even when unavailable.")
        self.assertEqual(missing["availability"], "cell_budget_exceeded_before_expansion")
        self.assertIsNone(missing["dimension"])
        assumptions = {"coordinates": [{"shape": [1, 1], "length": 1}, {"shape": [1, 2], "length": 2}],
                       "models": [{"id": "constant", "powers": [], "remainder_amplitude": 0, "remainder_power": 1}],
                       "minimum_points": 2, "drop_smallest": [0]}
        ref = self.call(worker, "compare_sizes", experiment_ids=[first["experiment_id"], missing["experiment_id"]], qs=[2],
                        finite_size=assumptions, reason="Explicit FSS with missing-size accounting.")
        report = json.loads(worker.numerical_session.resources[ref["resource"]])["result"]
        self.assertEqual(report["requested_spectrum_sizes"], 2)
        self.assertEqual(report["computed_spectrum_sizes"], 1)
        self.assertEqual(report["size_coverage"], "incomplete")
        self.assertTrue(report["series"][0]["missing_points"])
        self.assertIsNone(report["bulk_gap"])
        with patch.object(finite_size, "assess", side_effect=AssertionError("Inspection and freezing cannot fit")):
            self.assertIsNone(self.call(worker, "guide")["next"])
            study = self.freeze(worker)
        self.assertNotIn("first-round.json", study["files"])
        numerical.validate_history(blind_history(study,worker.numerical_session.document),worker.numerical_session.document)

    def test_run_budget_preserves_a_ready_uncomputed_size(self):
        worker = self.worker(max_cells=2, max_runs=1)
        first = self.call(worker, "create_experiment", shape=[1, 1], reason="Finite control.")
        self.call(worker, "run", experiment_id=first["experiment_id"])
        pending = self.call(worker, "create_experiment", shape=[1, 2], reason="Requested size beyond the current run count.")
        self.assertEqual(pending["availability"], "ready")
        with self.assertRaises(WorkerRefused):
            self.call(worker, "run", experiment_id=pending["experiment_id"])
        ref = self.call(worker, "compare_sizes", experiment_ids=[first["experiment_id"], pending["experiment_id"]], reason="Keep unexecuted intent.")
        result = json.loads(worker.numerical_session.resources[ref["resource"]])["result"]
        self.assertEqual(result["size_coverage"], "incomplete")
        self.assertEqual(result["scaling_assessment"], "not_performed")
        self.freeze(worker)

    def test_failed_measurement_does_not_discard_states_or_other_observations(self):
        from autotqft.realization import observables
        worker = self.worker()
        experiment_id = self.call(worker, "create_experiment", reason="One finite eigensystem, independent measurements.")
        run = self.call(worker, "run", experiment_id=experiment_id["experiment_id"])
        before = (worker.numerical_session.root / run["arrays"]["resource"]).read_bytes()
        with patch.object(observables, "local_diagnostics", side_effect=RuntimeError("injected estimator failure")):
            failed = self.call(worker, "measure", experiment_id=experiment_id["experiment_id"], kind="local", qs=[2], factor_indices=[0], pairs=[],
                               memory_bytes=2**28, reason="Local estimator failure control.")
        self.assertEqual(failed["status"], "implementation_failure")
        entropy = self.call(worker, "measure", experiment_id=experiment_id["experiment_id"], kind="entanglement", qs=[2], regions=[[0]],
                            memory_bytes=2**28, reason="An independent entropy still uses the retained state.")
        self.assertEqual(entropy["status"], "computed")
        self.assertEqual(before, (worker.numerical_session.root / run["arrays"]["resource"]).read_bytes())
        self.assertEqual(len(self.freeze(worker)["measurements"]), 2)


class HistoricalFrameTest(unittest.TestCase):
    """Actual frozen states are reused; old attempts and interpretations stay old."""

    def test_historical_mes_dependencies_survive_derived_measurements_and_another_followup(self):
        from autotqft.realization import low_energy, topological_observables as topo
        from autotqft.realization.study_handoff import blind_history
        first = self.followup('mes-source')
        references = []
        for region, cycle in zip([[0], [1], [0]], [[1, 0], [0, 1], [1, 1]]):
            ref = self.measure(first, kind='mes', qs=[1], regions=[region],
                boundary_cycle=cycle, mes_options={'starts': 4, 'seed': 81})
            self.assertEqual(ref['status'], 'computed')
            references.append({'measurement': 'history/s0002/'+ref['resource'],
                               'basis_index': 0, 'column_order': [0]})
        self.freeze(first)
        originals = {p: p.read_bytes() for root in (self.original.run_root, first.run_root)
                     for p in root.rglob('*') if p.is_file()}
        with patch.object(dense, 'solve', side_effect=AssertionError('No repeated ED')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No repeated sparse ED')), \
             patch.object(topo, 'mes', side_effect=AssertionError('No repeated MES search')):
            later = self.followup('mes-derived', previous=first)
            for count in (2, 3):
                ref = self.measure(later, kind='modular_s', regions=None,
                                   mes_bases=references[:count])
                self.assertEqual(ref['status'], 'computed')
                payload = json.loads(later.numerical_session.resources[ref['resource']])
                self.assertEqual([r['resource'] for r in payload['source_measurements']],
                                 [r['measurement'] for r in references[:count]])
                self.assertEqual(payload['source_run']['resource'],
                                 'history/s0001/runs/p0001/record.json')
                if count == 3:
                    self.assertEqual(payload['result']['dimension_candidates'][0]['status'], 'conditional_S_ratios')
                else:
                    self.assertNotIn('dimension_candidates', payload['result'])
            composite = self.measure(later, kind='mapping_class', regions=None,
                mes_bases=references[:1], generator_product='U*S^-1',
                action=[{'factor_permutation': [1, 0]}], mapping_class='T S^-1',
                cycle_action=[[-1, 1], [-1, 0]], framing='Finite binding control, not a Dehn-twist proof.')
            self.assertEqual(composite['status'], 'computed')
            payload = json.loads(later.numerical_session.resources[composite['resource']])
            self.assertIsNone(payload['result']['T'])
            action = {k: v for k, v in payload['request'].items() if k != 'generator_product'}
            measured = self.call(later, 'measure', **action)
            self.assertEqual(measured['status'], 'computed')
            projected = json.loads(later.numerical_session.resources[measured['resource']])
            self.assertNotIn('candidates', projected['result'])
            self.assertEqual(projected['result']['matrix'], payload['result']['projection']['matrix'])
            self.assertEqual(projected['source_measurements'], payload['source_measurements'])
            with self.assertRaisesRegex(WorkerRefused, 'exactly one source'):
                self.call(later, 'measure', experiment_id='history/s0001/p0002', kind='modular_s',
                          mes_bases=references[:2], memory_bytes=256*2**20,
                          reason='A caller cannot override the MES source.')
            resource = references[0]['measurement']
            raw = later.numerical_session.resources[resource]
            later.numerical_session.resources[resource] = raw+b' '
            with self.assertRaises(WorkerRefused):
                self.measure(later, kind='modular_s', regions=None, mes_bases=references[:2])
            later.numerical_session.resources[resource] = raw
            result = self.freeze(later)
            numerical.validate_history(blind_history(result, later.numerical_session.document),
                                       later.numerical_session.document)
            final = self.followup('mes-reopened', previous=later)
            self.assertEqual(len(final.numerical_session.history['studies']), 3)
            self.assertEqual(self.measure(final, kind='modular_s', regions=None,
                                         mes_bases=references[:2])['status'], 'computed')
            self.freeze(final)
        self.assertTrue(all(p.read_bytes() == raw for p, raw in originals.items()))

    def setUp(self):
        from autotqft.realization.observables_test import two_spins
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root/'model.json'
        document = two_spins()
        document['id'] = 'TARGET_INFORMATION_NOT_FOR_NUMERICAL_HISTORY'
        self.source.write_bytes(numerical.encoded(document))
        self.policy = {**POLICY, 'max_dimension': 16, 'max_cells': 2, 'memory_bytes': 512*2**20}
        numerical.prepare_task(self.source, self.root/'original-input', self.policy)
        self.original = Worker(self.root/'original', 'numerical-study', numerical_task=self.root/'original-input')
        for shape in ([1, 1], [1, 2]):
            experiment_id = self.call(self.original, 'create_experiment', shape=shape, reason='Two small original physical instances.')
            self.assertEqual(self.call(self.original, 'run', experiment_id=experiment_id['experiment_id'])['status'], 'computed')
        self.freeze(self.original)

    def call(self, worker, verb, **params):
        value = worker.dispatch('numerical-study.'+verb, params)
        worker.checkpoint()
        return value

    def freeze(self, worker):
        from autotqft.realization.study_handoff import reopen_numerical
        self.call(worker, 'analyze', observations='Only original finite physical evidence.',
                  limitations='No target, phase verdict or thermodynamic extrapolation.', next_questions='Choose further physical observations.')
        return reopen_numerical(worker.run_root, worker.numerical_session.document)

    def followup(self, name, previous=None, *, frames=True):
        from autotqft.realization.study_handoff import blind_history, reopen_numerical
        previous = previous or self.original
        physical = previous.numerical_session.document
        history = blind_history(reopen_numerical(previous.run_root, physical), physical)
        numerical.prepare_task(self.source, self.root/(name+'-input'), self.policy, history=history,
                               history_run=previous.run_root if frames else None)
        return Worker(self.root/name, 'numerical-study', numerical_task=self.root/(name+'-input'))

    def measure(self, worker, **options):
        params = {'experiment_id': 'history/s0001/p0001', 'kind': 'entanglement',
            'qs': [1, 2], 'regions': [[0]], 'memory_bytes': 256*2**20,
            'reason': 'Measure the same archived physical states, without repeating ED.', **options}
        if 'mes_bases' in options:
            del params['experiment_id'], params['qs']
        return self.call(worker, 'measure', **{k: v for k, v in params.items() if v is not None})

    def test_modular_analysis_reuses_mes_from_original_and_history_based_studies(self):
        from autotqft.realization import low_energy, observables as obs, topological_observables as topo
        from autotqft.realization.study_handoff import reopen_numerical
        original = Worker(self.root/'mes-original', 'numerical-study', numerical_task=self.root/'original-input')
        experiment_id = self.call(original, 'create_experiment', shape=[1, 1], reason='Small measurement provenance control.')['experiment_id']
        self.call(original, 'run', experiment_id=experiment_id)

        def mes(worker, source, region, cycle):
            return self.call(worker, 'measure', experiment_id=source, kind='mes', qs=[1], regions=[region],
                boundary_cycle=cycle, mes_options={'starts': 4, 'seed': 81}, memory_bytes=256*2**20,
                reason='One-column provenance control; no modular physics claim.')

        initial = [mes(original, experiment_id, [0], [1, 0]), mes(original, experiment_id, [1], [0, 1])]
        self.freeze(original)
        self.policy['max_runs'] = 0
        text_only = self.followup('mes-text', original, frames=False)
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No historical ED arrays')), \
             patch.object(topo, 'mes', side_effect=AssertionError('No repeated MES search')):
            reused = self.call(text_only, 'measure', kind='modular_s', memory_bytes=256*2**20,
                mes_bases=[{'measurement': 'history/s0001/'+r['resource'], 'basis_index': 0,
                            'column_order': [0]} for r in initial], reason='Reuse original small MES matrices only.')
            self.assertEqual(reused['status'], 'computed')
            self.freeze(text_only)
        second = self.followup('mes-second', original)
        # A later MES record can itself refer to an older historical frame.
        later = mes(second, 'history/s0001/p0001', [1], [0, 1])

        def selection(resource):
            return {'measurement': resource, 'basis_index': 0, 'column_order': [0]}

        with patch.object(dense, 'solve', side_effect=AssertionError('No ED for retained MES')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No native ED for retained MES')), \
             patch.object(topo, 'mes', side_effect=AssertionError('No repeated MES search')):
            chosen = [selection('history/s0001/'+r['resource']) for r in initial]
            measured = self.call(second, 'measure', kind='modular_s',
                mes_bases=chosen, memory_bytes=256*2**20, reason='Reuse original frozen MES measurements.')
            result = json.loads(second.numerical_session.resources[measured['resource']])
            self.assertEqual([r['resource'] for r in result['source_measurements']], [r['measurement'] for r in chosen])
            np.testing.assert_allclose(obs.matrix_from_record(result['result']['raw_overlap']), [[1.]], atol=1e-12)
            self.freeze(second)
            third = self.followup('mes-third', second)
            mixed = [chosen[0], selection('history/s0002/'+later['resource'])]
            measured = self.call(third, 'measure', kind='modular_s',
                mes_bases=mixed, memory_bytes=256*2**20, reason='Reuse original and history-based MES together.')
            self.assertEqual(measured['status'], 'computed')
            generator = self.call(third, 'measure', kind='mapping_class',
                mes_bases=[mixed[1]], generator_product='U*S^-1',
                action=[{'factor_indices': [0], 'matrix': obs.matrix_record(-np.eye(2))}],
                mapping_class='U*S^-1', cycle_action=[[1, -1], [1, 0]],
                framing='Phase and provenance control only.', memory_bytes=256*2**20,
                reason='Reuse a MES whose original source was already historical.')
            value = json.loads(third.numerical_session.resources[generator['resource']])
            np.testing.assert_allclose(obs.matrix_from_record(value['result']['candidates'][0]['U']), [[-1.]], atol=1e-12)
            action_request = dict(value['request'])
            del action_request['generator_product']
            action_request.update(mapping_class='S^2', cycle_action=[[-1, 0], [0, -1]],
                reason='An action in a historical MES frame needs no U*S^-1 hypothesis.')
            action = self.call(third, 'measure', **action_request)
            projected = json.loads(third.numerical_session.resources[action['resource']])
            self.assertEqual(projected['source_measurements'], value['source_measurements'])
            np.testing.assert_allclose(obs.matrix_from_record(projected['result']['matrix']), [[-1.]], atol=1e-12)
            self.assertNotIn('candidates', projected['result'])
            with self.assertRaisesRegex(WorkerRefused, 'do not repeat qs'):
                self.call(third, 'measure', kind='modular_s', qs=[2],
                    mes_bases=mixed, memory_bytes=256*2**20, reason='A different prefix cannot reuse these bases.')
            frozen = self.freeze(third)
            self.assertEqual(frozen['attempts'], [])
            self.assertEqual(len(frozen['measurements']), 3)
        # Reopening consumes the authoritative bound historical catalogue.
        path = third.numerical_session.root/'inputs/history.json'
        path.write_bytes(path.read_bytes()+b'\n')
        with self.assertRaises(ValueError):
            reopen_numerical(third.run_root, third.numerical_session.document)

    def test_new_blind_measurements_and_size_comparison_reuse_original_bytes_across_two_followups(self):
        from autotqft.realization import low_energy, matrix_free
        from autotqft.realization.study_handoff import blind_history
        import hashlib
        originals = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.original.run_root.rglob('*') if p.is_file()}
        with patch.object(dense, 'solve', side_effect=AssertionError('No ED during historical measurement')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No native ED during historical measurement')), \
             patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No H assembly during historical measurement')):
            self.policy['max_runs'] = 0
            next_worker = self.followup('next')
            visible = self.call(next_worker, 'describe')
            self.assertTrue(all(r['states_available'] for r in visible['history'][0]['frames']))
            measured = self.measure(next_worker)
            self.assertEqual(measured['status'], 'computed')
            self.assertEqual(measured['source_run']['resource'], 'history/s0001/runs/p0001/record.json')
            local = self.measure(next_worker, kind='local', regions=None)
            self.assertEqual(local['status'], 'computed')
            ref = self.call(next_worker, 'compare_sizes', experiment_ids=['history/s0001/p0001', 'history/s0001/p0002'],
                            qs=[1, 2], reason='Original distinct finite sizes, with no new fit assumptions.')
            comparison = json.loads(next_worker.numerical_session.resources[ref['resource']])['result']
            for series in comparison['series']:
                for point in series['points']:
                    original_session = self.original.numerical_session
                    record = original_session.runs[point['plan'].rsplit('/', 1)[1]]
                    prefixes = json.loads(original_session.resources[record['prefixes']['resource']])
                    self.assertEqual(point['gap_assessment'], prefixes['prefixes'][series['q']-1]['gap_assessment'])
            result = self.freeze(next_worker)
            self.assertEqual(result['attempts'], [])
            self.assertEqual(result['raw_arrays'], [])
            self.assertEqual(len(result['measurements']), 2)
            self.assertEqual(result['input_bindings']['policy.json'], numerical.binding(numerical.encoded(self.policy)))
            numerical.validate_history(blind_history(result, next_worker.numerical_session.document), next_worker.numerical_session.document)
            third = self.followup('third', next_worker)
            self.assertEqual(self.measure(third)['status'], 'computed')
            third_result = self.freeze(third)
            self.assertEqual(third_result['attempts'], [])
            self.assertEqual(len(third.numerical_session.history['studies']), 2)
        self.assertEqual(originals, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in originals})
        self.assertNotIn(b'TARGET_INFORMATION', b'\n'.join(next_worker.numerical_session.resources.values()))

    def test_text_only_history_allows_size_analysis_but_does_not_recompute_missing_states(self):
        self.policy['max_runs'] = 0
        next_worker = self.followup('text-only', frames=False)
        self.assertFalse(any(r['states_available'] for r in self.call(next_worker, 'describe')['history'][0]['frames']))
        with patch.object(dense, 'solve', side_effect=AssertionError('Missing states must not trigger ED')):
            with self.assertRaisesRegex(WorkerRefused, 'states were not supplied'):
                self.measure(next_worker)
            with self.assertRaises(WorkerRefused):
                self.call(next_worker, 'run', experiment_id='history/s0001/p0001')
            new = self.call(next_worker, 'create_experiment', reason='Zero computation allocation must also refuse a new solve.')
            with self.assertRaisesRegex(WorkerRefused, 'count is exhausted'):
                self.call(next_worker, 'run', experiment_id=new['experiment_id'])
            self.call(next_worker, 'compare_sizes', experiment_ids=['history/s0001/p0001', 'history/s0001/p0002'],
                      qs=[1], reason='Reinspect supplied spectra without state arrays.')
            self.assertEqual(self.freeze(next_worker)['attempts'], [])

    def test_compact_complete_history_keeps_original_margins_without_inventing_selection(self):
        from autotqft.realization import low_energy
        numerical.prepare_task(self.source, self.root/'compact-input', self.policy)
        compact = Worker(self.root/'compact', 'numerical-study', numerical_task=self.root/'compact-input')
        # The original complete-spectrum writer predates heuristic selection and
        # modern subspace assessments. Exercise its actual compact output.
        with patch.object(numerical.spectral_window, 'screen',
                          side_effect=lambda summary, *args, **kwargs: dense.spectral_prefixes(summary)):
            for shape in ([1, 1], [1, 2]):
                experiment_id = self.call(compact, 'create_experiment', shape=shape, reason='Original complete-spectrum format.')
                self.assertEqual(self.call(compact, 'run', experiment_id=experiment_id['experiment_id'])['status'], 'computed')
        self.freeze(compact)
        self.policy['max_runs'] = 0
        with patch.object(dense, 'solve', side_effect=AssertionError('No repeated ED')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No partial ED')), \
             patch.object(np, 'load', side_effect=AssertionError('No state-array loading')), \
             patch.object(numerical.spectral_window, 'screen', side_effect=AssertionError('No new screening')):
            next_worker = self.followup('compact-next', compact, frames=False)
            ref = self.call(next_worker, 'compare_sizes',
                            experiment_ids=['history/s0001/p0001', 'history/s0001/p0002'], qs=[1, 4],
                            reason='Retain original complete-spectrum descriptions and unknown selection.')
            result = json.loads(next_worker.numerical_session.resources[ref['resource']])['result']
            for series in result['series']:
                for point in series['points']:
                    record = compact.numerical_session.runs[point['plan'].rsplit('/', 1)[1]]
                    prefixes = json.loads(compact.numerical_session.resources[record['prefixes']['resource']])
                    self.assertIsNone(point['candidate_at_this_size'])
                    self.assertIsNone(point['prefix_basis'])
                    self.assertEqual(point['coverage'], 'complete_unreduced_finite_product_space')
                    self.assertEqual(point['spectral_scope'], prefixes['scope'])
                    original = prefixes['prefixes'][series['q']-1]
                    self.assertEqual({k: point[k] for k in original if k != 'q'},
                                     {k: v for k, v in original.items() if k != 'q'})
                    self.assertNotIn('gap_assessment', point)
            final_prefix = next(s for s in result['series'] if s['q'] == 4)['points'][0]
            self.assertFalse(final_prefix['exterior_covered'])
            self.assertIsNone(final_prefix['exterior_gap'])
            self.assertIsNone(result['bulk_gap'])
            self.assertIsNone(result['topological_GSD'])
            self.assertEqual(self.freeze(next_worker)['attempts'], [])

    def test_transport_can_join_historical_and_new_frames_without_new_solves(self):
        from autotqft.realization import matrix_free, observables
        next_worker = self.followup('transport')
        experiment_id = self.call(next_worker, 'create_experiment', reason='Independent tiny repeated instance for the transport join.')['experiment_id']
        self.call(next_worker, 'run', experiment_id=experiment_id)
        with patch.object(dense, 'solve', side_effect=AssertionError('No new transport solve')), \
             patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No transport assembly')):
            measured = self.measure(next_worker, kind='transport', regions=None, qs=[2],
                path_experiment_ids=['history/s0001/p0001', experiment_id, 'history/s0001/p0001'])
            self.assertEqual(measured['status'], 'computed')
            value = json.loads(next_worker.numerical_session.resources[measured['resource']])
            np.testing.assert_allclose(observables.matrix_from_record(value['result']['holonomy']), np.eye(2), atol=1e-13)
            self.assertEqual(self.freeze(next_worker)['attempts'], [{'plan': experiment_id, 'status': 'computed'}])

    def test_partial_history_preserves_original_solver_scope_and_precision(self):
        from autotqft.realization import low_energy, matrix_free
        from autotqft.realization.partial_study_test import noncommuting_model
        source = noncommuting_model()
        source['instance']['shape'] = [2, 1]
        self.source.write_bytes(numerical.encoded(source))
        self.policy['low_energy'] = {'dense_pilot_max_dimension': 4, 'initial_count': 2,
            'max_count': 8, 'memory_bytes': self.policy['memory_bytes']}
        numerical.prepare_task(self.source, self.root/'partial-input', self.policy)
        partial = Worker(self.root/'partial', 'numerical-study', numerical_task=self.root/'partial-input')
        self.call(partial, 'create_experiment', method='matrix_free', reason='A real partial-frame history control.')
        result = self.call(partial, 'run', experiment_id='p0001')
        self.assertEqual(result['status'], 'computed')
        original = json.loads(partial.numerical_session.resources[result['summary']['resource']])
        self.assertLess(original['returned_count'], original['dimension'])
        self.freeze(partial)
        with patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No repeated partial ED')), \
             patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No repeated partial H')):
            next_worker = self.followup('partial-next', partial)
            selected = numerical.retained_frame(next_worker.numerical_session, 'history/s0001/p0001', 256*2**20)
            self.assertEqual(selected.quality, original['quality'])
            self.assertEqual(selected.states.dtype.name, 'float64')
            measured = self.measure(next_worker, qs=[1])
            self.assertIn(measured['status'], {'computed', 'unavailable'})
            payload = json.loads(next_worker.numerical_session.resources[measured['resource']])
            reference = payload['spectral_evidence_reference']
            retained = json.loads(next_worker.numerical_session.resources[reference['resource']])
            self.assertEqual(retained['coverage'], 'unresolved')
            self.assertFalse(retained['lowest_indices_checked'])
            self.assertEqual(self.freeze(next_worker)['attempts'], [])

    def test_historical_arrays_are_bound_on_input_measurement_and_public_reopen(self):
        from autotqft.realization.study_handoff import reopen_numerical
        next_worker = self.followup('tamper')
        self.measure(next_worker)
        self.freeze(next_worker)
        array = numerical.retained_path(next_worker.numerical_session, 'history/s0001/p0001')/'runs/p0001/arrays.npz'
        raw = array.read_bytes()
        array.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
        with self.assertRaises(ValueError):
            reopen_numerical(next_worker.run_root, next_worker.numerical_session.document)
        with self.assertRaises(ValueError):
            numerical.task_inputs(self.root/'tamper-input')

    def test_historical_source_identity_and_closed_input_inventory_are_required(self):
        from autotqft.realization.study_handoff import blind_history, reopen_numerical
        physical = self.original.numerical_session.document
        history = blind_history(reopen_numerical(self.original.run_root, physical), physical)
        altered = deepcopy(history)
        altered['studies'][0]['ledger_binding']['sha256'] = '0'*64
        with self.assertRaisesRegex(ValueError, 'complete original'):
            numerical.prepare_task(self.source, self.root/'wrong-input', self.policy, history=altered,
                                   history_run=self.original.run_root)
        next_worker = self.followup('inventory')
        with self.assertRaises(WorkerRefused):
            self.measure(next_worker, experiment_id='history/s0002/p0001')
        references = self.root/'inventory-input/frames.json'
        value = json.loads(references.read_bytes())
        value['unbound'] = str(self.root)
        references.write_bytes(numerical.encoded(value))
        with self.assertRaisesRegex(ValueError, 'outside the bound'):
            numerical.task_inputs(self.root/'inventory-input')


if __name__ == "__main__":
    unittest.main()
