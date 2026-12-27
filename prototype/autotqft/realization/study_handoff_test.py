"""Actual tiny numerical joins and separate comparison/proposer continuation.

The category fixture is transport-only; actual retained-category reopening is
qualified separately. No simulated analysis establishes a physical phase.
"""

from autotqft.realization import legacy_study_test_support

from autotqft.lattice.materials_test import fixture_tree, fixture_file, inline_fixture
from autotqft.realization.lattice_program_test import candidate_ref, read_feedback
from copy import deepcopy
import importlib.util
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import WorkerRefused
from autotqft.realization.legacy_study_test_support import Worker
from autotqft.realization import study_handoff as handoff
from autotqft.realization.lattice_task import binding, freeze_task, json_text, read_task
from autotqft.realization.legacy_study_test_support import prepare_task
from autotqft.realization import numerical_program, research_loop
from autotqft.realization.dense_reference import ReferenceUnavailable


ROOT = Path(__file__).resolve().parents[3]
CATEGORY = {"fixture": "category transport only; public-reader join mocked",
            "construction_context": {"subject": {"sha256": "2"*64, "byte_count": 1}},
            "retained_result_reference": {"sha256": "1"*64, "byte_count": 1},
            "retained_result": {"body": {"artifacts": {"complete_presentation": {"sha256": "2"*64, "byte_count": 1}}}}}


def bind_comparison_control(session, prediction=None):
    """Supply the input subject for finite arithmetic tests, without a category-proof claim."""
    session.kinds['inputs/category.json'] = 'category'
    session.resources['inputs/category.json'] = json_text(CATEGORY).encode()
    session.kinds['inputs/interpretation.json'] = 'topological_qualification'
    session.resources['inputs/interpretation.json'] = json_text({
        **(prediction or {}), 'retained_result_reference': CATEGORY['retained_result_reference'],
        'complete_presentation_reference': CATEGORY['retained_result']['body']['artifacts']['complete_presentation']}).encode()


def setup_fixture(root, *, literature_access=None, policy_name="access.json", physical_conditions=None, preference=None):
    """Create real proposal and numerical records using their existing writers."""
    root = Path(root)
    files = {"category.json": ("category", json_text(CATEGORY).encode()),
             "brief.md": ("brief", b"A scoped interface control."),
             "interpretation.json": ("physical_interpretation", b'{"fixture":"conditional target data"}')}
    if literature_access is not None:
        files[policy_name] = ("research_policy", json_text({"literature_access": literature_access}).encode())
    if preference is not None:
        files['preference.txt'] = ('research_preference', preference.encode())
    freeze_task(root / "proposal-input", role="lattice_proposer", files=files)
    author = Worker(root / "proposal", "lattice-proposal", lattice_task=root / "proposal-input")
    model = (fixture_file(ROOT / "harness/contracts/examples/lattice-v2/binary-cell.json")).read_text()
    author.dispatch("lattice-proposal.write", {"name": "model.json", "text": model})
    author.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Fixture density Hamiltonian; no independent source-conformance claim."})
    condition_input = {}
    if physical_conditions is not None:
        author.dispatch('lattice-proposal.write', {'name':'conditions.json', 'text':json_text(physical_conditions)})
        condition_input['physical_conditions'] = 'conditions.json'
    author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md", "assembly_notes": ["Transport control."], **condition_input})
    author.checkpoint()
    prepare_task(fixture_file(root / "proposal/lattice/revisions/r0001/model.json"), root / "numerical-input",
                 {"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9})
    numerical = Worker(root / "numerical", "numerical-study", numerical_task=root / "numerical-input")
    numerical.dispatch("numerical-study.create_experiment", {"shape": [1, 1], "reason": "Complete tiny reference spectrum."})
    numerical.dispatch("numerical-study.run", {"experiment_id": "p0001"})
    numerical.dispatch("numerical-study.create_experiment", {"shape": [1, 1], "reason": "A separately recorded unavailable-attempt control."})
    with patch("autotqft.realization.numerical_program.dense_reference.solve", side_effect=ReferenceUnavailable("Synthetic unavailable capability.")):
        numerical.dispatch("numerical-study.run", {"experiment_id": "p0002"})
    numerical.dispatch("numerical-study.analyze", {"observations": "One full finite spectrum and one operational nonresult.",
                       "limitations": "No scaling or phase discrimination.", "next_questions": "Further qualified evidence."})
    numerical.checkpoint()
    return numerical


def comparison_args(worker=None):
    analysis = "inputs/blind-analysis.json"
    if worker is not None:
        index = worker.comparison_session.index
        analysis = "inputs/" + index["numerical_resources"][index["numerical"]["analysis"]["resource"]]["name"]
    return {"summary": {"hypothesis": "The candidate realizes the supplied target at low energy.",
            "scope": "The selected tiny finite instance; no thermodynamic inference.",
            "assessment": {"direction": "NO_DIRECTIONAL_EVIDENCE", "discrimination": "NO_VALID_COMPARISON",
                           "robustness": "NOT_ASSESSED", "data_adequacy": "INSUFFICIENT_DATA"},
            "evidence_strength": "Insufficient: a tiny spectrum and one unavailable attempt.",
            "reasoning": "Neither topological order nor target discrimination has been tested.",
            "limitations": "Scripted assessment, not a scientific phase identification."},
            "comparisons": [{"claim": "A thermodynamic target has not been identified.",
            "assumptions": "A finite spectrum alone is insufficient.", "relation": "unresolved",
            "reasoning": "The tiny computed case and unavailable attempt remain distinct.",
            "limitations": "Synthetic interpretation; no scientific classification.",
            "target_resources": ["inputs/interpretation.json"],
            "evidence_resources": [analysis]}],
            "alternatives": "Ordinary mechanisms remain unresolved.", "missing_evidence": "Scaling and discriminating observations.",
            "feedback": "Review the candidate without rewriting the original study."}


class ModularQuantityTest(unittest.TestCase):
    """Finite algebra/interpretation controls; physical applicability is separate."""

    @classmethod
    def setUpClass(cls):
        from autotqft.verification.tqft import (
            derive_pointed, derive_self_dual, PROFILE, SELF_DUAL_PROFILE, POINTED_PROFILE)
        from autotqft.realization.tqft_interpretation_test import (
            presentation, fibonacci_presentation, ising_presentation, cyclic_four_presentation)
        cls.targets = [derive_pointed(presentation('0010'), profile=PROFILE), derive_self_dual(fibonacci_presentation(), profile=SELF_DUAL_PROFILE),
                       derive_self_dual(ising_presentation(), profile=SELF_DUAL_PROFILE),
                       derive_pointed(cyclic_four_presentation(), profile=POINTED_PROFILE)]

    def compare(self, target, record, **kwargs):
        from autotqft.realization.comparison_program import finite_quantity_comparison
        return finite_quantity_comparison('modular_data', target, record, {}, **kwargs)

    def arrays(self, target):
        from autotqft.backends import exact_algebraic
        d = target['derived_data']
        def scalar(value):
            if isinstance(value, dict) and set(value) == {'rational'}:
                return value['rational'][0]/value['rational'][1]
            return complex(value) if type(value) is int else complex(exact_algebraic.decode(value))
        return (np.array([[scalar(v) for v in row] for row in d['normalized_S']]),
                np.array([scalar(v) for v in d['twists']]))

    def measurement(self, target, order=None, *, inverse_s=False, inverse_t=False, phases=None):
        from autotqft.realization import topological_observables as topo
        s, t = self.arrays(target)
        q = len(t)
        order = list(range(q)) if order is None else order
        basis = np.eye(q, dtype=np.complex128)[:, order]
        if phases is not None:
            basis *= phases
        s = s.conj().T if inverse_s else s
        t = t.conj() if inverse_t else t
        physical = np.exp(.37j)*np.diag(t)@s.conj().T
        result = topo.modular_generator_candidates(topo.mapping_class_matrix(basis, physical@basis), word='U*S^-1')
        return {'status': 'computed', 'request': {'kind': 'mapping_class', 'generator_product': 'U*S^-1',
            'cycle_action': [[1, 1], [-1, 0]], 'framing': 'Algebra control; no microscopic mapping-class claim.'},
            'result': result}

    def correspondence(self, order, **kwargs):
        return {'target_indices': order, 's_direction': 'forward', 'twist_direction': 'forward',
                'reason': 'Explicit test construction; no target-search alignment.', **kwargs}

    def test_joint_complex_data_nonabelian_dimensions_and_all_vacua(self):
        from autotqft.realization.observables import matrix_from_record
        rng = np.random.default_rng(295031)
        for target in self.targets:
            q = len(target['derived_data']['labels'])
            for inverse_s, inverse_t in ((False, False), (True, False), (False, True), (True, True)):
                order = rng.permutation(q).tolist()
                record = self.measurement(target, order, inverse_s=inverse_s, inverse_t=inverse_t,
                    phases=np.exp(1j*rng.normal(size=q)))
                original = deepcopy(record)
                answer = self.compare(target, record, tolerance=1e-12,
                    correspondence=self.correspondence(order,
                        s_direction='inverse' if inverse_s else 'forward', twist_direction='inverse' if inverse_t else 'forward'))
                self.assertEqual(answer['status'], 'compared')
                self.assertEqual(len(answer['branches']), q)
                v = order.index(target['derived_data']['vacuum_index'])
                row = answer['branches'][v]
                self.assertEqual(row['status'], 'compared_conditionally')
                for name in ('S', 'relative_twist', 'quantum_dimensions', 'total_quantum_dimension'):
                    self.assertTrue(row[name]['within_comparison_tolerance'], (name, row))
                self.assertEqual(row['dimension_diagnostics']['error_status'], 'not_estimated')
                self.assertIsNone(row['dimension_diagnostics']['entry_error_bound'])
                # The numerical result exists before a target is available;
                # comparison adds the prediction, not another extraction.
                for name in ('quantum_dimensions', 'total_quantum_dimension'):
                    self.assertEqual(row[name]['observed'], record['result']['candidates'][v]['dimensions'][name])
                for i, other in enumerate(answer['branches']):
                    if i != v and other['source_status'] != 'unresolved_vacuum_anchor':
                        self.assertEqual(other['status'], 'vacuum_correspondence_conflict')
                self.assertEqual(record, original)
                json.dumps(answer, allow_nan=False)
        fibonacci = self.targets[1]
        answer = self.compare(fibonacci, self.measurement(fibonacci), correspondence=self.correspondence([0, 1]))
        row = answer['branches'][0]
        phi = (1+math.sqrt(5))/2
        np.testing.assert_allclose(matrix_from_record(row['quantum_dimensions']['observed'])[:, 0], [1, phi], atol=2e-14)
        self.assertAlmostEqual(matrix_from_record(row['total_quantum_dimension']['observed'])[0, 0].real, math.sqrt(1+phi*phi))
        self.assertIsNone(row['S']['within_comparison_tolerance'])

    def test_direct_s_comparison_keeps_every_vacuum_and_has_no_twists(self):
        from autotqft.realization import topological_observables as topo
        for target in self.targets:
            s, _ = self.arrays(target)
            q = len(s)
            order = list(reversed(range(q)))
            basis = np.eye(q, dtype=np.complex128)[:, order]*np.exp(.23j*np.arange(q))
            projected = topo.mapping_class_matrix(basis, np.exp(.51j)*s@basis)
            record = {'status': 'computed', 'request': {'kind': 'mapping_class', 'generator_product': 'S'},
                      'result': topo.modular_generator_candidates(projected, word='S')}
            original = deepcopy(record)
            compared = self.compare(target, record, tolerance=1e-12, correspondence=self.correspondence(order))
            self.assertEqual(compared['status'], 'compared')
            self.assertEqual(len(compared['branches']), q)
            vacuum = order.index(target['derived_data']['vacuum_index'])
            self.assertTrue(compared['branches'][vacuum]['S']['within_comparison_tolerance'])
            self.assertTrue(compared['branches'][vacuum]['quantum_dimensions']['within_comparison_tolerance'])
            self.assertTrue(all('relative_twist' not in c for c in compared['branches']))
            self.assertEqual(record, original)

    def test_unknown_correspondence_and_directions_do_not_fit_target(self):
        target = self.targets[-1]
        record = self.measurement(target)
        answer = self.compare(target, record, tolerance=1e-10)
        self.assertEqual(answer['status'], 'unresolved')
        self.assertEqual(len(answer['branches']), 4)
        for row in answer['branches']:
            self.assertIsNone(row['S']['predicted'])
            self.assertIsNone(row['relative_twist']['within_comparison_tolerance'])
        missing = self.compare(target, record, correspondence={'target_indices': [0, 1, 2, 3], 'reason': 'Labels only.'})
        self.assertIsNone(missing['branches'][0]['S']['predicted'])
        self.assertIsNone(missing['branches'][0]['relative_twist']['predicted'])
        self.assertIsNotNone(missing['branches'][0]['quantum_dimensions']['predicted'])

    def test_wrong_chirality_and_labels_remain_complex_discrepancies(self):
        target = self.targets[-1]
        record = self.measurement(target, inverse_s=True, inverse_t=True)
        answer = self.compare(target, record, tolerance=1e-6, correspondence=self.correspondence([0, 1, 2, 3]))
        row = answer['branches'][0]
        self.assertFalse(row['S']['within_comparison_tolerance'])
        self.assertGreater(row['S']['max_entry_discrepancy'], .9)
        self.assertFalse(row['relative_twist']['within_comparison_tolerance'])
        wrong_labels = self.compare(target, self.measurement(target), tolerance=1e-6,
            correspondence=self.correspondence([0, 2, 1, 3]))
        self.assertFalse(wrong_labels['branches'][0]['S']['within_comparison_tolerance'])
        self.assertFalse(wrong_labels['branches'][0]['relative_twist']['within_comparison_tolerance'])

    def test_physical_selection_reuses_original_matrices_without_stored_dimensions(self):
        from autotqft.realization import numerical_program as numerical, observables as obs
        for target in self.targets:
            s, t = self.arrays(target)
            order = list(reversed(range(len(t))))
            vacuum = order.index(target['derived_data']['vacuum_index'])
            measured = self.measurement(target, order)
            for candidate in measured['result']['candidates']:
                candidate.pop('dimensions', None)
            before = deepcopy(measured)
            ref = {'resource': 'measurements/m0001.json', **numerical.binding(numerical.encoded(measured))}
            selected = numerical.interpreted_modular_data([{'measurement': ref['resource'],
                'vacuum_column': vacuum, 'reason': 'Known physical basis order in the independent algebra control.'}],
                {ref['resource']: ref}, lambda _: measured)[0]
            np.testing.assert_allclose(obs.matrix_from_record(selected['S']), s[np.ix_(order, order)], atol=1e-12)
            np.testing.assert_allclose(obs.matrix_from_record(selected['relative_twist']), np.diag(t[order]), atol=1e-12)
            expected_d = s[0, order]/s[0, 0]
            np.testing.assert_allclose(obs.matrix_from_record(selected['dimensions']['quantum_dimensions'])[:, 0],
                                       expected_d, atol=1e-12)
            self.assertEqual(selected['source_status'], 'computed_conditional')
            self.assertEqual(measured, before)

    def test_target_vacuum_need_not_be_first_and_target_order_is_not_measured_order(self):
        target = deepcopy(self.targets[-1])
        original = target['derived_data']
        order = [2, 3, 0, 1]
        target['derived_data'] = {**original, 'vacuum_index': 2,
            **{key: [original[key][i] for i in order] for key in ('labels', 'twists', 'quantum_dimensions')},
            'normalized_S': [[original['normalized_S'][i][j] for j in order] for i in order]}
        measured_order = [3, 1, 0, 2]
        answer = self.compare(target, self.measurement(target, measured_order), tolerance=1e-12,
                              correspondence=self.correspondence(measured_order))
        row = answer['branches'][3]
        self.assertEqual(row['vacuum_column'], 3)
        self.assertTrue(row['S']['within_comparison_tolerance'])
        self.assertTrue(row['relative_twist']['within_comparison_tolerance'])

    def test_finite_overlap_and_leakage_cannot_be_repaired_by_comparison(self):
        from autotqft.realization import topological_observables as topo, observables as obs
        target = self.targets[1]
        s, t = self.arrays(target)
        v = np.array([[1., .025], [0., math.sqrt(1-.025**2)], [0., 0.]])
        u = np.eye(3, dtype=np.complex128); u[:2, :2] = np.diag(t)@s.conj().T
        changed = u@v; changed[2, 0] = .04
        record = self.measurement(target)
        record['result'] = topo.modular_generator_candidates(topo.mapping_class_matrix(v, changed), word='U*S^-1')
        original = deepcopy(record)
        answer = self.compare(target, record, tolerance=.1, correspondence=self.correspondence([0, 1]))
        self.assertEqual(answer['source_status'], 'unresolved_modular_interpretation')
        self.assertGreater(answer['source_diagnostics']['projection']['leakage_frobenius'], .03)
        self.assertGreater(answer['source_diagnostics']['projection']['source_orthogonality_error'], .03)
        self.assertEqual(answer['physical_regime'], 'not_established_by_this_comparison')
        self.assertTrue(answer['branches'][0]['S']['within_comparison_tolerance'])
        self.assertEqual(answer['branches'][0]['source_status'], 'finite_decomposition_only')
        np.testing.assert_array_equal(obs.matrix_from_record(answer['branches'][0]['S']['observed']),
                                      obs.matrix_from_record(record['result']['candidates'][0]['S']))
        from autotqft.realization.numerical_program import interpreted_modular_data, encoded, binding
        ref = {'resource': 'measurements/m0001.json', **binding(encoded(record))}
        interpreted = interpreted_modular_data([{'measurement': ref['resource'], 'vacuum_column': 0,
            'reason': 'Diagnostic branch only: physical leakage is unresolved.'}],
            {ref['resource']: ref}, lambda _: record)[0]
        self.assertEqual(interpreted['source_status'], 'finite_decomposition_only')
        self.assertEqual(interpreted['S'], record['result']['candidates'][0]['S'])
        self.assertEqual(interpreted['measurement'], ref)
        self.assertEqual(record, original)

    def test_three_cut_dimensions_keep_complex_finite_errors_and_zero_anchor(self):
        from autotqft.realization import observables as obs
        target = self.targets[1]
        s, _ = self.arrays(target)
        s[0, 1] += .02j
        record = {'status': 'computed', 'request': {'kind': 'modular_s'},
                  'result': {'status': 'finite_overlap_estimate', 'S': obs.matrix_record(s), 'cycles': [[1, 0], [0, 1], [1, 1]]}}
        answer = self.compare(target, record, tolerance=1e-4, correspondence=self.correspondence([0, 1]))
        row = answer['branches'][0]
        self.assertFalse(row['quantum_dimensions']['within_comparison_tolerance'])
        self.assertGreater(obs.matrix_from_record(row['quantum_dimensions']['observed'])[1, 0].imag, .03)
        for value in (0., np.nextafter(0., 1.)):
            s[0, 0] = value
            record['result']['S'] = obs.matrix_record(s)
            answer = self.compare(target, record, correspondence=self.correspondence([0, 1]))
            self.assertNotIn('quantum_dimensions', answer['branches'][0])
            json.dumps(answer, allow_nan=False)

    def test_uninterpreted_actions_two_cut_overlaps_and_wrong_rank_stay_unavailable(self):
        target = self.targets[0]
        record = self.measurement(self.targets[1])
        answer = self.compare(target, record, correspondence=self.correspondence([0, 1, 2, 3]))
        self.assertEqual(answer['status'], 'unresolved')
        self.assertTrue(all(row['status'] == 'dimension_mismatch' for row in answer['branches']))
        record['request'].pop('generator_product')
        with self.assertRaisesRegex(ValueError, 'uninterpreted'):
            self.compare(target, record)
        record['request'] = {'kind': 'modular_s'}
        record['result'] = {'S': None, 'status': 'computed_overlap_with_label_ambiguity', 'raw_overlap': [[1.]]}
        answer = self.compare(target, record)
        self.assertEqual(answer['status'], 'observation_unavailable')
        self.assertEqual(answer['source_diagnostics']['raw_overlap'], [[1.]])
        unsupported = deepcopy(target); unsupported['physical_scope']['type'] = 'fermionic_spin_TQFT'
        self.assertEqual(self.compare(unsupported, record)['status'], 'prediction_unavailable')

    def test_invalid_correspondences_and_precision_are_not_silently_ignored(self):
        target = self.targets[1]
        record = self.measurement(target)
        for order in ([0, 0], [0], [0, 2], [False, 1]):
            with self.assertRaises(ValueError):
                self.compare(target, record, correspondence=self.correspondence(order))
        for tolerance in (0., -1., float('inf'), float('nan'), True):
            with self.assertRaises(ValueError):
                self.compare(target, record, tolerance=tolerance)

    def test_discrimination_uses_only_predictions_compared_in_the_measured_frame(self):
        from sympy import conjugate
        from autotqft.backends import exact_algebraic as exact
        from autotqft.realization.comparison_program import assessment_facts

        for case in ('distinct_T', 'identical', 'inverse_T', 'S_only', 'directions_absent', 'distinct_S'):
            with self.subTest(case=case):
                target = self.targets[-1] if case == 'distinct_S' else self.targets[1]
                alternative = deepcopy(target)
                data = alternative['derived_data']
                if case != 'identical':
                    def mirror(value):
                        return exact.serialize(conjugate(value if type(value) is int else exact.decode(value)))
                    data['twists'] = [mirror(v) for v in data['twists']]
                    data['normalized_S'] = [[mirror(v) for v in row] for row in data['normalized_S']]
                # Relabelling metadata supplies no new physical observable.
                data['labels'] = ['alternative_'+str(i) for i in range(len(data['labels']))]
                measurement = self.measurement(target)
                if case in {'S_only', 'distinct_S'}:
                    measurement = {'status': 'computed', 'request': {'kind': 'modular_s'},
                        'result': {'status': 'computed_three_cut_S',
                                   'S': measurement['result']['candidates'][0]['S']}}
                order = list(range(len(data['labels'])))
                correspondence = self.correspondence(order)
                if case == 'directions_absent':
                    correspondence = {'target_indices': order, 'reason': 'Only dimension ratios compared.'}
                changed = {**correspondence, **({'twist_direction': 'inverse'} if case == 'inverse_T' else {})}
                quantities = [self.compare(prediction, measurement, correspondence=given, tolerance=1e-8)
                    for prediction, given in ((target, correspondence), (alternative, changed))]
                self.assertTrue(all(q['status'] == 'compared' for q in quantities))
                for q, source in zip(quantities, ('inputs/interpretation.json', 'inputs/alternative.json')):
                    q['prediction'] = {'resource': source}
                    q['observation'] = {'resource': 'inputs/one-measurement.json'}
                keys = ['quantities/q0001.json', 'quantities/q0002.json']
                resources = {key: json_text(value).encode() for key, value in zip(keys, quantities)}
                resources['inputs/alternative.json'] = json_text(alternative).encode()
                session = SimpleNamespace(index={'numerical_resources': {}, 'numerical': {}},
                    resources=resources, kinds={'inputs/interpretation.json': 'physical_interpretation',
                                                'inputs/alternative.json': 'reference'},
                    ledger={'quantity_comparisons': [{'resource': key} for key in keys]})
                bind_comparison_control(session, target)
                args = comparison_args()
                args['comparisons'][0].update(relation='compatible', evidence_resources=[keys[0]])
                args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
                    'target_resources': ['inputs/alternative.json'], 'evidence_resources': [keys[1]]})
                args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
                args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                               'comparison_indices': [1], 'result': 'disfavored'}]
                if case in {'distinct_T', 'distinct_S'}:
                    self.assertEqual(assessment_facts(args, session)['target_comparison_indices'], [0])
                else:
                    with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                        assessment_facts(args, session)

    def test_discrimination_does_not_mix_conflicting_joint_correspondences(self):
        from autotqft.realization.comparison_program import assessment_facts
        target = self.targets[-1]  # Original complex cyclic-four S and twists.
        measurement = self.measurement(target)
        order = list(range(len(target['derived_data']['labels'])))
        values = [self.compare(target, measurement,
            correspondence=self.correspondence(order, s_direction=s, twist_direction=t))
            for s, t in (('forward', 'forward'), ('inverse', 'inverse'), ('forward', 'inverse'))]
        session = SimpleNamespace(index={'numerical_resources': {}, 'numerical': {}},
            resources={'inputs/alternative.json': json_text(target).encode()},
            kinds={'inputs/interpretation.json': 'physical_interpretation', 'inputs/alternative.json': 'reference'},
            ledger={'quantity_comparisons': []})
        bind_comparison_control(session, target)
        def retain(value, *, alternative=False, observation='inputs/one-measurement.json'):
            key = 'quantities/q%04d.json' % (len(session.ledger['quantity_comparisons'])+1)
            source = 'inputs/alternative.json' if alternative else 'inputs/interpretation.json'
            session.resources[key] = json_text({**value, 'observation': {'resource': observation},
                                                'prediction': {'resource': source}}).encode()
            session.ledger['quantity_comparisons'].append({'resource': key})
            return key
        keys = [retain(value, alternative=i == 2) for i, value in enumerate(values)]
        equal_views = [retain(v, alternative=True) for v in values[:2]]
        split_hybrid = []
        for field, direction in (('s_direction', 'forward'), ('twist_direction', 'inverse')):
            value = self.compare(target, measurement, correspondence={
                'target_indices': order, field: direction, 'reason': 'Split joint-correspondence control.'})
            split_hybrid.append(retain(value, alternative=True))
        for focal in (keys[:2], keys[1::-1]):
            args = comparison_args()
            args['comparisons'][0].update(relation='compatible', evidence_resources=[focal[0]])
            args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'unresolved',
                                       'evidence_resources': [focal[1]]})
            args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
                'target_resources': ['inputs/alternative.json'], 'evidence_resources': [keys[2]]})
            args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
            args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                           'comparison_indices': [2], 'result': 'disfavored'}]
            # No complete focal prediction equals the alternative. A match
            # assembled from the S of one and twists of another is artificial.
            self.assertEqual(assessment_facts(args, session)['target_comparison_indices'], [0, 1])
            args['comparisons'][2]['evidence_resources'] = split_hybrid
            self.assertEqual(assessment_facts(args, session)['target_comparison_indices'], [0, 1])
            # Genuinely equal whole-record views still cannot distinguish,
            # even when the hypothesis cites conflicting correspondence branches.
            args['comparisons'][2]['evidence_resources'] = equal_views
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                assessment_facts(args, session)
        # Ambiguity in one observation does not disable a compatible join of
        # split S/twist comparisons on another original observation.
        partials = []
        for direction in ('s_direction', 'twist_direction'):
            correspondence = {'target_indices': order, direction: 'forward', 'reason': 'Partial algebra control.'}
            value = self.compare(target, measurement, correspondence=correspondence)
            key = retain(value, observation='inputs/another-measurement.json')
            partials.append(retain(value, alternative=True, observation='inputs/another-measurement.json'))
            args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'evidence_resources': [key]})
        args['comparisons'][2]['evidence_resources'] = partials
        with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
            assessment_facts(args, session)

    def test_schema_integral_float_modular_indices_preserve_original_request(self):
        target = self.targets[1]
        measured = self.measurement(target)
        whole = self.correspondence([1, 0])
        floating = self.correspondence([1., 0.])
        original = deepcopy(floating)
        expected = self.compare(target, measured, correspondence=whole)
        actual = self.compare(target, measured, correspondence=floating)
        self.assertEqual(actual, expected)
        self.assertEqual(floating, original)
        self.assertTrue(all(type(i) is float for i in actual['correspondence']['target_indices']))
        for invalid in ([0, 1.5], [False, 1], [0, 0], [-1, 0]):
            with self.assertRaises(ValueError):
                self.compare(target, measured, correspondence=self.correspondence(invalid))


class StudyHandoffTest(unittest.TestCase):

    def test_explicit_unrestricted_conditions_survive_numerical_comparison_and_feedback(self):
        root = self.root/'explicit-scope'
        numerical = setup_fixture(root, physical_conditions={'charges':[]})
        self.addCleanup(numerical.close)
        handoff.prepare_comparison_task(root/'comparison-input', proposal_run=root/'proposal',
            revision='r0001', category_root=self.root/'category', numerical_run=root/'numerical')
        comparison = Worker(root/'comparison', 'target-comparison', comparison_task=root/'comparison-input')
        self.addCleanup(comparison.close)
        comparison.dispatch('target-comparison.assess', comparison_args(comparison)); comparison.checkpoint()
        checked = handoff.reopen_comparison(comparison.run_root)
        handoff.prepare_feedback_task(root/'feedback-input', comparison_run=comparison.run_root)
        author = Worker(root/'feedback', 'lattice-proposal', root/'feedback-input')
        self.addCleanup(author.close)
        previous = author.dispatch('lattice-proposal.describe',{})['predecessor']
        condition_resource = previous['physical_conditions_resource']
        original = fixture_file(root/'proposal/lattice/revisions/r0001/physical_conditions.json').read_bytes()
        self.assertEqual(author.dispatch('lattice-proposal.read',{'resource':condition_resource})['text'].encode(), original)
        author.dispatch('lattice-proposal.decide', {'candidate':'inputs/proposal-record.json','action':'stop',
            'stop_kind':'complete_episode', 'reason':'Finite transport control complete; no phase inference.',
            'sources':previous['required_feedback']})
        author.checkpoint()
        handoff.reopen_feedback(author.run_root, checked)
        restored = Worker(root/'restored', 'lattice-proposal', root/'feedback-input', lattice_context=author.run_root)
        self.addCleanup(restored.close)
        self.assertEqual(restored.dispatch('lattice-proposal.read',{'resource':condition_resource})['text'].encode(), original)

    def test_comparison_preparation_preserves_a_continued_numerical_owner(self):
        from autotqft.realization import numerical_storage as storage
        initial = Worker(self.root/'initial-study', 'numerical-study', numerical_task=self.root/'numerical-input')
        self.addCleanup(initial.close)
        key = initial.dispatch('numerical-study.create_experiment', {
            'shape': [1, 1], 'reason': 'Complete finite spectrum for the handoff control.'})['experiment_id']
        self.assertEqual(initial.dispatch('numerical-study.run', {'experiment_id': key})['status'], 'computed')
        initial.checkpoint()
        initial.close()
        continued = Worker(self.root/'continued-study', 'numerical-study',
            numerical_task=self.root/'numerical-input', numerical_context=initial.run_root)
        self.addCleanup(continued.close)
        continued.dispatch('numerical-study.analyze', {
            'observations': 'One actual finite spectrum.', 'limitations': 'No phase inference.',
            'next_questions': 'A separately prepared comparison.'})
        continued.checkpoint()
        physical = continued.numerical_session.document
        expected = handoff.reopen_numerical(continued.run_root, physical)
        for parent in (initial.run_root, storage.study_root(continued.run_root)):
            bad = parent/'runs/comparison-input'
            with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                handoff.prepare_comparison_task(bad, proposal_run=self.root/'proposal', revision='r0001',
                    category_root=self.root/'category', numerical_run=continued.run_root)
            self.assertFalse(bad.exists())
        comparison = self.quantity_worker(numerical_run=continued.run_root)
        comparison.dispatch('target-comparison.assess', comparison_args(comparison))
        comparison.checkpoint()
        handoff.reopen_comparison(comparison.run_root)
        self.assertEqual(handoff.reopen_numerical(continued.run_root, physical), expected)

    def test_results_only_numerical_archive_reaches_comparison_and_feedback(self):
        physical = self.numerical.numerical_session.document
        expected = handoff.reopen_numerical(self.numerical.run_root, physical)
        archive = self.root/'numerical-results'
        handoff.export_numerical(self.numerical.run_root, archive, physical, retain_states=[])
        self.assertFalse(list(archive.rglob('*.npz')) + list(archive.rglob('*.h5')))
        self.numerical.close()
        hidden = self.root/'original-not-at-its-old-location'
        self.numerical.run_root.rename(hidden)
        comparison = self.quantity_worker(numerical_run=archive)
        comparison.dispatch('target-comparison.assess', comparison_args(comparison))
        comparison.checkpoint()
        handoff.reopen_comparison(comparison.run_root)
        handoff.prepare_feedback_task(self.root/'results-feedback', comparison_run=comparison.run_root)
        author = Worker(self.root/'results-author', 'lattice-proposal', lattice_task=self.root/'results-feedback')
        self.addCleanup(author.close)
        guidance = author.dispatch('lattice-proposal.describe', {})['decision_guidance']
        self.assertIn('inputs/comparison.json', guidance['required_sources'])
        self.assertEqual(handoff.reopen_numerical(archive, physical), expected)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.numerical = setup_fixture(self.root)
        patched = patch.object(handoff, "export_category_input", return_value=deepcopy(CATEGORY))
        patched.start()
        self.addCleanup(patched.stop)

    def prepare(self, output="comparison-input"):
        return handoff.prepare_comparison_task(self.root / output, proposal_run=self.root / "proposal",
                    revision="r0001", category_root=self.root / "category", numerical_run=self.root / "numerical")

    def snapshot(self):
        return {str(p.relative_to(self.root)): fixture_file(p).read_bytes() for name in ("proposal", "numerical")
                for p in fixture_tree(self.root / name) }

    def test_comparison_inquiry_guidance_reaches_structured_worker(self):
        self.prepare()
        task = self.root/'comparison-input'
        comparison = Worker(self.root/'comparison', 'target-comparison', comparison_task=task)
        self.addCleanup(comparison.close)
        brief = comparison.dispatch('target-comparison.read', {'resource': 'inputs/brief.md'})
        self.assertEqual(brief['text'].count(handoff.COMPARISON_INQUIRY_GUIDANCE), 1)

    def test_numerical_feedback_preserves_preference_and_original_context_across_reuse(self):
        for preference in ('exact', 'microscopic', 'neutral'):
            with self.subTest(preference=preference):
                root = self.root/preference
                numerical = setup_fixture(root, preference=preference)
                self.addCleanup(numerical.close)
                # Preferences and target-aware feedback do not enter blind numerics.
                self.assertNotIn('inputs/preference.txt', numerical.numerical_session.resources)
                handoff.prepare_comparison_task(root/'comparison-input', proposal_run=root/'proposal',
                    revision='r0001', category_root=self.root/'category', numerical_run=root/'numerical')
                comparison = Worker(root/'comparison', 'target-comparison', comparison_task=root/'comparison-input')
                self.addCleanup(comparison.close)
                comparison.dispatch('target-comparison.assess', comparison_args())
                comparison.checkpoint()
                handoff.prepare_feedback_task(root/'feedback-input', comparison_run=comparison.run_root)
                author = Worker(root/'feedback', 'lattice-proposal', lattice_task=root/'feedback-input')
                self.addCleanup(author.close)
                description = author.dispatch('lattice-proposal.describe', {})
                self.assertEqual(description['research_preference'], preference)
                sources = description['decision_guidance']['required_sources']
                self.assertEqual(len(sources), 2)
                reports = [author.lattice_session.resources[name] for name in sources]
                model = json.loads(author.lattice_session.resources['inputs/proposal-model.json'])
                model['terms'][-1]['coefficient'] = 7
                author.dispatch('lattice-proposal.write', {'name': 'changed.json', 'text': json_text(model)})
                good = author.dispatch('lattice-proposal.propose', {'model': 'changed.json',
                    'source': description['predecessor']['source_resource'], 'predecessor': 'previous',
                    'change_reason': 'Study another coupling after finite evidence.', 'assembly_notes': ['Interface control, no phase claim.']})
                author.checkpoint()
                candidate = handoff.reopen_proposal(author.run_root, good['revision'], self.root/'category')
                for ordinal in range(2):
                    for raw in reports:
                        self.assertIn(raw, [item[1] for item in candidate['context'].values()])
                    task, run = root/('reuse-input-%d' % ordinal), root/('reuse-%d' % ordinal)
                    freeze_task(task, role='lattice_proposer', files=handoff.candidate_inputs(candidate=candidate))
                    author = Worker(run, 'lattice-proposal', lattice_task=task)
                    self.addCleanup(author.close)
                    description = author.dispatch('lattice-proposal.describe', {})
                    self.assertEqual(description['research_preference'], preference)
                    self.assertEqual(description['decision_guidance']['required_sources'], [])
                    good = author.dispatch('lattice-proposal.propose', {'model': 'inputs/proposal-model.json',
                        'source': description['predecessor']['source_resource'], 'predecessor': 'previous',
                        'change_reason': 'Retain original context through independent reuse.', 'assembly_notes': ['Original evidence is historical, not successor certification.']})
                    author.checkpoint()
                    candidate = handoff.reopen_proposal(run, good['revision'], self.root/'category')
                for raw in reports:
                    self.assertIn(raw, [item[1] for item in candidate['context'].values()])

    def test_proposal_category_reference_and_recorded_embedded_target(self):
        path = self.root/'proposal/lattice/revisions/r0001/proposal.json'
        original = fixture_file(path).read_bytes()
        proposal = json.loads(original)
        category = (fixture_file(self.root/'proposal/lattice/inputs/category.json')).read_bytes()
        self.assertNotIn('category_input', proposal)
        self.assertEqual(proposal['category_resource'],
            {'resource': 'inputs/category.json', **binding(category)})

        def reopen():
            return handoff.reopen_proposal(self.root/'proposal', 'r0001', self.root/'category')

        self.assertEqual(reopen()['context']['category.json'][1], category)
        for field, value in [('resource', 'inputs/other.json'), ('sha256', '0'*64),
                             ('byte_count', len(category)+1)]:
            with self.subTest(field=field):
                changed = deepcopy(proposal)
                changed['category_resource'][field] = value
                fixture_file(path).write_text(json_text(changed))
                with self.assertRaisesRegex(ValueError, 'Changed (research artifact|selected candidate resource)'):
                    reopen()
        # Reconstruct the earlier producer's actual format for legacy semantic
        # checks. A new bound proposal cannot be repackaged without changing its
        # recorded identity; ordinary old evidence remains read-only.
        fixture_file(path).write_bytes(original)
        inline_fixture(self.root / 'proposal/lattice')
        ledger_path = self.root/'proposal/worker/ledger.json'
        ledger = json.loads(fixture_file(ledger_path).read_bytes())
        del ledger['lattice_proposal']['resources']
        record = ledger['lattice_proposal']['revisions'][0]
        del record['proposal_binding']
        (fixture_file(path.parent/'record.json')).write_text(json_text(record))
        fixture_file(ledger_path).write_text(json_text(ledger))
        legacy = deepcopy(proposal)
        del legacy['category_resource']
        del legacy['research_context']
        fixture_file(path).write_text(json_text(legacy))
        with self.assertRaisesRegex(ValueError, 'target does not match'):
            reopen()
        legacy['category_input'] = CATEGORY
        fixture_file(path).write_text(json_text(legacy))
        before = fixture_file(path).read_bytes()
        self.assertEqual(reopen()['context']['category.json'][1], category)
        self.assertEqual(fixture_file(path).read_bytes(), before)
        for document in (legacy, proposal):
            changed = {**document, 'category_input': {'different': 'target'}}
            fixture_file(path).write_text(json_text(changed))
            with self.assertRaisesRegex(ValueError, 'target does not match'):
                reopen()
        fixture_file(path).write_bytes(original)

    def test_comparison_refuses_changed_proposal_explanation_before_freezing_inputs(self):
        path = self.root/'proposal/lattice/revisions/r0001/proposal.json'
        proposal = json.loads(fixture_file(path).read_bytes())
        proposal['source']['text'] = 'A changed explanation unsupported by the retained source.'
        proposal['assembly']['notes'] = ['Changed assumptions.']
        fixture_file(path).write_text(json_text(proposal))
        with self.assertRaisesRegex(ValueError, 'Changed (research artifact|selected candidate resource)'):
            self.prepare()
        self.assertFalse((self.root/'comparison-input').exists())

    def test_feedback_composition_writes_only_the_final_task(self):
        self.prepare()
        comparison = Worker(self.root/'comparison', 'target-comparison',
                            comparison_task=self.root/'comparison-input')
        comparison.dispatch('target-comparison.assess', comparison_args(comparison))
        comparison.checkpoint()
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root) }
        from autotqft.realization.construction_research import construction_inputs
        files = construction_inputs(handoff.feedback_inputs(comparison.run_root),
                                    research_run=self.root/'proposal')
        self.assertEqual({p: fixture_file(p).read_bytes() for p in fixture_tree(self.root) }, before)
        freeze_task(self.root/'final-input', role='lattice_proposer', files=files)
        feedback = Worker(self.root/'feedback', 'lattice-proposal', self.root/'final-input')
        previous = feedback.lattice_session.predecessor
        self.assertEqual(previous['feedback_stage'], 'numerical_comparison')
        feedback.dispatch('lattice-proposal.decide', {'action': 'study', 'reason': 'The limited finite evidence needs another study.', 'candidate': candidate_ref(feedback, 'previous'), 'sources': previous['required_feedback']})
        feedback.checkpoint()
        self.assertEqual(handoff.reopen_lattice_run(feedback.run_root)['decision']['action'], 'study')

    def quantity_worker(self, numerical_run=None, prediction=None, *, alternative=None):
        from autotqft.verification.tqft import derive_pointed, PROFILE
        from autotqft.realization.tqft_interpretation_test import presentation
        if numerical_run is None:
            self.prepare()
        else:
            handoff.prepare_comparison_task(self.root / "comparison-input", proposal_run=self.root / "proposal",
                revision="r0001", category_root=self.root / "category", numerical_run=numerical_run)
        manifest, inputs, _ = read_task(self.root / "comparison-input", role="target_comparison")
        files = {entry["name"]: (entry["kind"], inputs[entry["name"]]) for entry in manifest["files"]}
        prediction = {**(prediction if prediction is not None else derive_pointed(presentation("0010"), profile=PROFILE)), **CATEGORY}
        prediction["complete_presentation_reference"] = CATEGORY["retained_result"]["body"]["artifacts"]["complete_presentation"]
        files["interpretation.json"] = ("topological_qualification", json_text(prediction).encode())
        other = deepcopy(prediction if alternative is None else alternative)
        other["retained_result_reference"] = {"sha256": "3"*64, "byte_count": 1}
        other["complete_presentation_reference"] = {"sha256": "4"*64, "byte_count": 1}
        files["alternative.json"] = ("reference", json_text(other).encode())
        freeze_task(self.root / "quantity-input", role="target_comparison", files=files)
        return Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "quantity-input")

    def modular_handoff(self, method):
        from autotqft.realization import dense_reference, low_energy, mps, observables as obs
        from autotqft.verification.tqft import derive_pointed, POINTED_PROFILE
        from autotqft.realization.mps_test import OPTIONS
        policy = {'max_dimension': 32, 'max_cells': 8, 'max_runs': 1,
                  'memory_bytes': 512*2**20, 'quality_tolerance': 1e-9}
        model = self.root/'proposal/lattice/revisions/r0001/model.json'
        prepare_task(fixture_file(model), self.root/'modular-input', policy)
        numerical = Worker(self.root/'modular-run', 'numerical-study', numerical_task=self.root/'modular-input')
        call = lambda verb, **params: numerical.dispatch('numerical-study.'+verb, params)
        plan = call('create_experiment', shape=[2, 1], **({'method': method, 'mps_options': OPTIONS} if method == 'dmrg' else {}))
        self.assertEqual(call('run', experiment_id=plan['experiment_id'])['status'], 'computed')
        refs = []
        for region, cycle in zip([[0], [1], [0]], [[1, 0], [0, 1], [1, 1]]):
            selection = ({'candidate_experiment_ids': [plan['experiment_id']]} if method == 'dmrg' else
                         {'experiment_id': plan['experiment_id'], 'qs': [1]})
            ref = call('measure', kind='mes', **selection, regions=[region], boundary_cycle=cycle,
                mes_options={'starts': 4, 'seed': 81}, memory_bytes=policy['memory_bytes'], reason='One-column finite consumer control.')
            self.assertEqual(ref['status'], 'computed')
            refs.append({'measurement': ref['resource'], 'basis_index': 0, 'column_order': [0]})
        measurements = [call('measure', kind='modular_s', mes_bases=refs, memory_bytes=policy['memory_bytes'],
                             reason='Three-cut retained overlap consumer.')]
        measurements.append(call('measure', kind='mapping_class', mes_bases=refs[:1], generator_product='U*S^-1',
            action=[{'factor_indices': [0], 'matrix': obs.matrix_record(-np.eye(2))}], mapping_class='U*S^-1',
            cycle_action=[[1, -1], [1, 0]], framing='Only a finite scalar action control; no topological qualification.',
            memory_bytes=policy['memory_bytes'], reason='Check common-phase removal and the complete consumer.'))
        for measurement in measurements:
            value = json.loads(numerical.numerical_session.resources[measurement['resource']])['result']
            ratios = (value['candidates'][0]['dimensions'] if 'candidates' in value
                      else value['dimension_candidates'][0])
            np.testing.assert_allclose(obs.matrix_from_record(ratios['total_quantum_dimension']), [[1.]], atol=1e-10)
            self.assertEqual(ratios['error_status'], 'not_estimated')
            self.assertIsNone(ratios['entry_error_bound'])
        analysis = {'observations': 'Finite one-column overlaps and action.', 'limitations': 'No bulk or topological claim.',
                    'next_questions': 'Test retained-data comparison and feedback.'}
        interpretations = [{'measurement': ref['resource'], 'vacuum_column': 0,
            'reason': 'The scalar control fixes the only column; its physical action is a protocol control, not a bulk claim.'}
            for ref in measurements]
        call('analyze', **analysis, modular_interpretations=interpretations); numerical.checkpoint()
        physical = numerical.numerical_session.document
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(numerical.run_root) }
        trivial = {'schema': 'spec@v3', 'indexing': 'scalar@v1', 'ring': 'trivial', 'cat': 'test',
            'labels': ['1'], 'unit': '1', 'multiplicity_free': True, 'unrecognised': [],
            'N': [['1', '1', '1', 1]], 'F': {}, 'R': {}}
        target = derive_pointed(trivial, profile=POINTED_PROFILE)
        self.assertEqual(target['status'], 'interpreted')
        with patch.object(dense_reference, 'solve', side_effect=AssertionError('No repeated ED')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No repeated sparse ED')), \
             patch.object(mps, 'load_result', side_effect=AssertionError('No MPS load for comparison')):
            retained = handoff.reopen_numerical(numerical.run_root, physical)
            prepare_task(fixture_file(model), self.root/'text-history-input', {**policy, 'max_runs': 0},
                         history=handoff.blind_history(retained, physical))
            later = Worker(self.root/'text-history', 'numerical-study', numerical_task=self.root/'text-history-input')
            later.dispatch('numerical-study.analyze', {**analysis, 'modular_interpretations': [
                {**row, 'measurement': 'history/s0001/'+row['measurement']} for row in interpretations]})
            later.checkpoint()
            from autotqft.realization.research_report import numerical_report
            report = numerical_report(later.run_root, base=self.root)
            self.assertIn('complex S retained', report)
            self.assertIn('relative twists not extracted', report)
            self.assertIn('relative twists retained', report)
            self.assertIn('numerical/inputs/history.json', report)
            worker = self.quantity_worker(numerical_run=later.run_root, prediction=target)
            session = worker.comparison_session
            for ref in measurements:
                self.assertEqual(ref['status'], 'computed')
                key = 'inputs/'+session.index['numerical_resources']['history/s0001/'+ref['resource']]['name']
                measured = json.loads(session.resources[key])
                path = (['result', 'candidates', 0, 'S']
                        if measured['request']['kind'] == 'mapping_class' else ['result', 'S'])
                # The actual conditional producer branch remains readable
                # through the selected-field comparison entry, too.
                selected = worker.dispatch('target-comparison.compare_quantity', {
                    'quantity': 'fermion_orbit_data', 'prediction': 'inputs/interpretation.json',
                    'observation': key, 'observation_paths': {'s': path}})
                self.assertEqual(selected['status'], 'prediction_unavailable')
                with self.assertRaises(WorkerRefused):
                    worker.dispatch('target-comparison.compare_quantity', {
                        'quantity': 'chiral_central_charge', 'prediction': 'inputs/interpretation.json',
                        'observation': key, 'observation_path': path})
                answer = worker.dispatch('target-comparison.compare_quantity', {'quantity': 'modular_data',
                    'observation': key, 'prediction': 'inputs/interpretation.json', 'tolerance': 1e-10,
                    'correspondence': {'target_indices': [0], 's_direction': 'forward', 'twist_direction': 'forward',
                                       'reason': 'Rank-one conditional comparison; no physical TQFT finding.'}})
                record = json.loads(session.resources[answer['resource']])
                self.assertEqual(record['status'], 'compared')
                self.assertTrue(record['branches'][0]['S']['within_comparison_tolerance'])
                self.assertEqual(record['physical_regime'], 'not_established_by_this_comparison')
                self.assertEqual(len(record['numerical_interpretations']), 2)
                for retained in record['numerical_interpretations']:
                    self.assertEqual(retained['measurement']['resource'], 'history/s0001/'+ref['resource'])
                    self.assertEqual(retained['vacuum_column'], 0)
                    np.testing.assert_allclose(obs.matrix_from_record(retained['S']), [[1.]], atol=1e-10)
                self.assertEqual(len(record['branches']), 1)
            args = comparison_args(worker)
            args['comparisons'][0]['evidence_resources'].append(answer['resource'])
            worker.dispatch('target-comparison.assess', args); worker.checkpoint()
            reopened = handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), 4)
            handoff.prepare_feedback_task(self.root/'modular-feedback-input', comparison_run=worker.run_root)
            feedback = Worker(self.root/'modular-feedback', 'lattice-proposal', self.root/'modular-feedback-input')
            _, files, _ = read_task(self.root/'modular-feedback-input')
            self.assertTrue(any(raw == session.resources[answer['resource']] for raw in files.values()))
            feedback.checkpoint()
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in fixture_tree(numerical.run_root) })

    def test_actual_ed_modular_measurements_reach_history_comparison_and_feedback(self):
        self.modular_handoff('dense')

    @unittest.skipUnless(importlib.util.find_spec('tenpy'), 'optional requirements-mps.txt')
    def test_actual_mps_modular_measurements_reach_history_comparison_and_feedback(self):
        self.modular_handoff('dmrg')

    def test_actual_tee_measurement_reopens_its_source_run_for_comparison(self):
        prepare_task(fixture_file(self.root / "proposal/lattice/revisions/r0001/model.json"), self.root / "tee-input",
            {"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9})
        numerical = Worker(self.root / "tee-run", "numerical-study", numerical_task=self.root / "tee-input")
        numerical.dispatch("numerical-study.create_experiment", {"shape": [2, 1], "reason": "Four-factor product-state entropy control."})
        numerical.dispatch("numerical-study.run", {"experiment_id": "p0001"})
        measured = numerical.dispatch("numerical-study.measure", {"experiment_id": "p0001", "kind": "tee", "qs": [1],
            "regions": [[0], [1], [2]], "construction": "kitaev_preskill", "memory_bytes": 256*1024**2,
            "reason": "Finite product-state entropy subtraction with separate geometry obligations."})
        self.assertEqual(measured["status"], "computed")
        numerical.dispatch("numerical-study.analyze", {"observations": "Finite entropy subtraction on a product state.",
            "limitations": "No geometric or bulk TEE inference.", "next_questions": "Retain missing state and geometry evidence."})
        numerical.checkpoint()
        worker = self.quantity_worker(numerical_run=self.root / "tee-run")
        session = worker.comparison_session
        key = "inputs/" + session.index["numerical_resources"][measured["resource"]]["name"]
        compared = worker.dispatch("target-comparison.compare_quantity", {
            "quantity": "tee_gamma", "observation": key, "prediction": "inputs/interpretation.json"})
        record = json.loads(session.resources[compared["resource"]])
        self.assertEqual(record["status"], "compared")
        self.assertEqual(record["states"][0]["observed_gamma_nats"], 0.)
        self.assertAlmostEqual(record["states"][0]["difference_nats"], -math.log(2))
        self.assertNotIn("within_stated_numerical_allowance", record["states"][0])
        worker.dispatch("target-comparison.assess", comparison_args(worker))
        worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(self.root / "comparison")["quantity_files"]), 1)

    @unittest.skipUnless(importlib.util.find_spec('tenpy'), 'optional requirements-mps.txt')
    def test_retained_mps_subtraction_reaches_comparison_without_spectral_or_state_error_upgrade(self):
        from autotqft.realization import mps
        from autotqft.realization.mps_test import OPTIONS

        policy = {'max_dimension': 256, 'max_cells': 8, 'max_runs': 1,
                  'memory_bytes': 512*2**20, 'quality_tolerance': 1e-9}
        model = self.root/'proposal/lattice/revisions/r0001/model.json'
        prepare_task(fixture_file(model), self.root/'mps-input', policy)
        original = Worker(self.root/'mps', 'numerical-study', numerical_task=self.root/'mps-input')
        experiment_id = original.dispatch('numerical-study.create_experiment', {'shape': [2, 1], 'method': 'dmrg',
            'mps_options': OPTIONS, 'reason': 'Finite MPS interface control; no topological claim.'})
        self.assertEqual(original.dispatch('numerical-study.run', {'experiment_id': experiment_id['experiment_id']})['status'], 'computed')
        analysis = {'observations': 'A retained finite variational state.',
                    'limitations': 'No state error bound, ground-space or scaling evidence.',
                    'next_questions': 'Finite observable receiving only.'}
        original.dispatch('numerical-study.analyze', analysis); original.checkpoint()
        physical = original.numerical_session.document
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(original.run_root) }
        with patch.object(mps, 'solve', side_effect=AssertionError('No solve in historical measurement/comparison')):
            prepare_task(fixture_file(model), self.root/'mps-remeasure-input', {**policy, 'max_runs': 0},
                history=handoff.blind_history(handoff.reopen_numerical(original.run_root, physical), physical),
                history_run=original.run_root)
            numerical = Worker(self.root/'mps-remeasure', 'numerical-study',
                               numerical_task=self.root/'mps-remeasure-input')
            measured = numerical.dispatch('numerical-study.measure', {'experiment_id': 'history/s0001/'+experiment_id['experiment_id'],
                'kind': 'tee', 'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill',
                'memory_bytes': policy['memory_bytes'], 'reason': 'Finite contraction, without a thermodynamic geometry claim.'})
            self.assertEqual(measured['status'], 'computed')
            numerical.dispatch('numerical-study.analyze', analysis); numerical.checkpoint()
            worker = self.quantity_worker(numerical_run=numerical.run_root)
            session = worker.comparison_session
            key = 'inputs/'+session.index['numerical_resources'][measured['resource']]['name']
            answer = worker.dispatch('target-comparison.compare_quantity', {
                'quantity': 'tee_gamma', 'observation': key, 'prediction': 'inputs/interpretation.json'})
            record = json.loads(session.resources[answer['resource']])
            self.assertEqual(record['status'], 'compared')
            self.assertIsNone(record['thermodynamic_gamma'])
            self.assertTrue(record['geometry_obligation'])
            self.assertNotIn('prefixes', record['data_dependencies'])
            self.assertTrue(record['data_dependencies']['arrays']['resource'].startswith('history/'))
            for state in record['states']:
                self.assertIsNotNone(state['observed_gamma_nats'])
                self.assertNotIn('state_error_allowance_nats', state)
                self.assertNotIn('within_stated_numerical_allowance', state)
            worker.dispatch('target-comparison.assess', comparison_args(worker)); worker.checkpoint()
            reopened = handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), 1)
            handoff.prepare_feedback_task(self.root/'mps-feedback-input', comparison_run=worker.run_root)
            feedback = Worker(self.root/'mps-feedback', 'lattice-proposal', self.root/'mps-feedback-input')
            _, files, _ = read_task(self.root/'mps-feedback-input')
            self.assertEqual(files[key.removeprefix('inputs/')], session.resources[key])
            page = feedback.dispatch('lattice-proposal.read', {'resource': key,
                'json_path': ['result', 'thermodynamic_gamma']})
            self.assertIsNone(json.loads(page['text']))
            feedback.checkpoint()
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in fixture_tree(original.run_root) })

    def test_historical_remeasurement_reaches_frozen_quantity_comparison_without_ed(self):
        from autotqft.realization import dense_reference, low_energy, matrix_free
        policy = {'max_dimension': 256, 'max_cells': 8, 'max_runs': 1, 'quality_tolerance': 1e-9}
        model = self.root/'proposal/lattice/revisions/r0001/model.json'
        prepare_task(fixture_file(model), self.root/'retained-input', policy)
        original = Worker(self.root/'retained', 'numerical-study', numerical_task=self.root/'retained-input')
        original.dispatch('numerical-study.create_experiment', {'shape': [2, 1], 'reason': 'Original four-factor reference.'})
        original.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
        analysis = {'observations': 'Original finite spectrum.', 'limitations': 'No phase claim.', 'next_questions': 'Independent subsequent observables.'}
        original.dispatch('numerical-study.analyze', analysis); original.checkpoint()
        physical = original.numerical_session.document
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(original.run_root) }
        with patch.object(dense_reference, 'solve', side_effect=AssertionError('No ED in remeasurement/comparison')), \
             patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No partial ED in remeasurement/comparison')), \
             patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No H construction in remeasurement/comparison')):
            prepare_task(fixture_file(model), self.root/'reanalysis-input', policy,
                history=handoff.blind_history(handoff.reopen_numerical(original.run_root, physical), physical),
                history_run=original.run_root)
            numerical = Worker(self.root/'reanalysis', 'numerical-study', numerical_task=self.root/'reanalysis-input')
            measured = numerical.dispatch('numerical-study.measure', {'experiment_id': 'history/s0001/p0001',
                'kind': 'tee', 'qs': [1], 'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill',
                'memory_bytes': 256*2**20, 'reason': 'Finite subtraction on original states; no scaling interpretation.'})
            numerical.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'reason': 'Keep an uncomputed different size explicit.'})
            sizes = numerical.dispatch('numerical-study.compare_sizes', {'experiment_ids': ['history/s0001/p0001', 'p0001'],
                'qs': [1], 'reason': 'Preserve original and uncomputed size evidence.'})
            numerical.dispatch('numerical-study.analyze', analysis); numerical.checkpoint()
            worker = self.quantity_worker(numerical_run=numerical.run_root)
            session = worker.comparison_session
            for quantity, resource in [('tee_gamma', measured['resource']),
                                       ('closed_surface_dimension', sizes['resource']),
                                       ('closed_surface_dimension', 'history/s0001/runs/p0001/prefixes.json')]:
                result = worker.dispatch('target-comparison.compare_quantity', {'quantity': quantity,
                    'observation': 'inputs/'+session.index['numerical_resources'][resource]['name'],
                    'prediction': 'inputs/interpretation.json'})
                value = json.loads(session.resources[result['resource']])
                self.assertTrue(any(ref['resource'].startswith('history/') for ref in value['data_dependencies'].values()))
            worker.dispatch('target-comparison.assess', comparison_args()); worker.checkpoint()
            self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 3)
            self.assertEqual(handoff.reopen_numerical(numerical.run_root, physical)['attempts'], [])
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})

    def test_legacy_informed_reanalysis_preserves_complete_history_for_comparison(self):
        physical = self.numerical.numerical_session.document
        policy = {**self.numerical.numerical_session.policy, 'max_runs': 0}
        model = self.root/'proposal/lattice/revisions/r0001/model.json'
        history = handoff.study_history(handoff.reopen_numerical(self.numerical.run_root, physical), physical)
        research = {'question': 'Reinterpret the retained spectrum under an explicit hypothesis.',
                    'resources': {'hypothesis.json': {'kind': 'reference', 'text': '{"q":2}'}}}
        original_validator = numerical_program.validate_research
        # Reconstruct a legacy record, then use today's unmodified readers.
        with patch.object(numerical_program, 'validate_research',
                          side_effect=lambda value, **_: original_validator(value)):
            prepare_task(fixture_file(model), self.root/'interpretation-only-input', policy, history=history,
                         history_run=self.numerical.run_root, research=research)
            fresh = Worker(self.root/'interpretation-only', 'numerical-study', numerical_task=self.root/'interpretation-only-input')
        analysis = {'observations': 'The supplied q is a hypothesis; the original finite evidence and failure remain unchanged.',
                    'limitations': 'No new observation or TQFT identification.', 'next_questions': 'Discriminating evidence remains needed.'}
        before = self.snapshot()
        fresh.dispatch('numerical-study.read', {'resource': 'history/s0001/analysis.json', 'json_path': ['observations']})
        fresh.dispatch('numerical-study.analyze', analysis); fresh.checkpoint()
        reopened = handoff.reopen_numerical(fresh.run_root, physical)
        self.assertEqual(reopened['attempts'], [])
        self.assertTrue(all(not reopened.get(k) for k in ('runs', 'measurements', 'size_analyses', 'sector_analyses', 'jobs')))
        retained = handoff.study_history(reopened, physical)
        numerical_program.validate_history(retained, physical)
        from autotqft.realization import research_report
        report = research_report.numerical_report(fresh.run_root, base=self.root)
        self.assertIn('supplier-declared target answers: unknown', report)
        self.assertNotIn('Original frozen blind analysis', report)
        self.assertNotIn('Blind interpretation and limits', report)
        self.assertEqual(retained['studies'][0], history['studies'][0])
        self.assertEqual(json.loads(retained['studies'][1]['files']['inputs/research.json']), research)
        with self.assertRaisesRegex(ValueError, 'supplied or unknown'):
            handoff.blind_history(reopened, physical)
        comparison = self.quantity_worker(numerical_run=fresh.run_root)
        comparison.dispatch('target-comparison.assess', comparison_args(comparison)); comparison.checkpoint()
        handoff.reopen_comparison(comparison.run_root)
        handoff.prepare_feedback_task(self.root/'interpretation-feedback', comparison_run=comparison.run_root)
        with self.assertRaisesRegex(ValueError, 'supplied or unknown'):
            prepare_task(fixture_file(model), self.root/'next-interpretation-input', policy, history=retained, history_run=fresh.run_root)
        self.assertFalse((self.root/'next-interpretation-input').exists())
        prepare_task(fixture_file(model), self.root/'empty-input', policy)
        empty = Worker(self.root/'empty-study', 'numerical-study', numerical_task=self.root/'empty-input')
        with self.assertRaises(WorkerRefused):
            empty.dispatch('numerical-study.analyze', analysis)
        self.assertEqual(before, self.snapshot())

    def test_historical_size_analysis_remains_eligible_for_registered_assessment(self):
        original = Worker(self.root/'size-original', 'numerical-study', numerical_task=self.root/'numerical-input')
        for shape in ([1, 1], [2, 1]):
            experiment_id = original.dispatch('numerical-study.create_experiment', {'shape': shape, 'reason': 'Original finite-size control.'})
            original.dispatch('numerical-study.run', {'experiment_id': experiment_id['experiment_id']})
        sizes = original.dispatch('numerical-study.compare_sizes', {
            'experiment_ids': ['p0001', 'p0002'], 'qs': [1], 'reason': 'Frozen original size analysis.'})
        analysis = {'observations': 'Retained finite evidence.', 'limitations': 'No bulk conclusion.',
                    'next_questions': 'Compare hypotheses on these original observations.'}
        original.dispatch('numerical-study.analyze', analysis); original.checkpoint()
        physical = original.numerical_session.document
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(original.run_root) }
        prepare_task(fixture_file(self.root/'proposal/lattice/revisions/r0001/model.json'), self.root/'history-input',
            {**original.numerical_session.policy, 'max_runs': 0},
            history=handoff.study_history(handoff.reopen_numerical(original.run_root, physical), physical),
            history_run=original.run_root)
        fresh = Worker(self.root/'history-run', 'numerical-study', numerical_task=self.root/'history-input')
        fresh.dispatch('numerical-study.measure', {'experiment_id': 'history/s0001/p0001',
            'kind': 'local_regions', 'qs': [1], 'regions': [[0]], 'memory_bytes': 256*2**20,
            'reason': 'One original-state observation; no new solve or size analysis.'})
        fresh.dispatch('numerical-study.analyze', analysis); fresh.checkpoint()
        worker = self.quantity_worker(numerical_run=fresh.run_root)
        session = worker.comparison_session
        key = 'inputs/'+session.index['numerical_resources']['history/s0001/'+sizes['resource']]['name']
        args = comparison_args(worker); args['registered_analyses'] = [key]
        result = worker.dispatch('target-comparison.assess', args)
        record = json.loads(session.resources[result['resource']])
        self.assertEqual(record['registered_analyses'], [{'resource': key, **binding(session.resources[key])}])
        catalogue = worker.dispatch('target-comparison.describe', {})['registered_analysis_resources']
        self.assertEqual([(r['resource'], r['study']) for r in catalogue], [(key, 'history/s0001')])
        worker.checkpoint(); handoff.reopen_comparison(worker.run_root)
        self.assertEqual(handoff.reopen_numerical(fresh.run_root, physical)['attempts'], [])
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})

    def test_comparison_selective_reads_preserve_the_original_resource(self):
        worker = self.quantity_worker()
        key = 'inputs/handoff.json'
        raw = worker.comparison_session.resources[key]
        keys = worker.dispatch('target-comparison.read', {'resource': key,
            'json_path': ['numerical'], 'keys_only': True})
        self.assertEqual(json.loads(keys['text']), list(json.loads(raw)['numerical']))
        self.assertEqual(keys['member_count'], len(json.loads(raw)['numerical']))
        self.assertNotIn('member_keys', keys)
        selected = worker.dispatch('target-comparison.read', {'resource': key,
            'json_path': ['numerical', 'attempts'], 'characters': 20})
        self.assertEqual(selected['element_count'], 2)
        self.assertEqual({k: selected[k] for k in ('sha256', 'byte_count')}, binding(raw))
        parts = [selected['text']]
        while selected['next_offset'] is not None:
            selected = worker.dispatch('target-comparison.read', {'resource': key,
                'json_path': ['numerical', 'attempts'], 'offset': selected['next_offset'], 'characters': 20})
            parts.append(selected['text'])
        self.assertEqual(json.loads(''.join(parts)), json.loads(raw)['numerical']['attempts'])
        with self.assertRaises(WorkerRefused):
            worker.dispatch('target-comparison.read', {'resource': key, 'json_path': ['numerical', 'attempts', 9]})
        with self.assertRaises(WorkerRefused):
            worker.dispatch('target-comparison.read', {'resource': '../numerical/analysis.json', 'json_path': []})
        self.assertEqual(worker.comparison_session.resources[key], raw)

    def test_comparison_batch_reads_preserve_attempts_and_exact_bindings(self):
        worker = self.quantity_worker()
        key = 'inputs/handoff.json'
        raw = worker.comparison_session.resources[key]
        paths = [['numerical', 'attempts'], ['numerical', 'attempts', 0]]
        batch = worker.dispatch('target-comparison.read', {
            'resource': key, 'json_paths': paths, 'characters': 20})
        self.assertEqual({k: batch[k] for k in ('sha256', 'byte_count')}, binding(raw))
        for path, page in zip(paths, batch['selections']):
            single = worker.dispatch('target-comparison.read', {
                'resource': key, 'json_path': path, 'characters': 20})
            self.assertEqual({'authority': batch['authority'], 'resource': batch['resource'], **page}, single)
        for params in ({'resource': key, 'json_paths': [paths[0], ['numerical', 'absent']]},
                       {'resource': '../numerical/analysis.json', 'json_paths': [[]]}):
            with self.assertRaises(WorkerRefused):
                worker.dispatch('target-comparison.read', params)
        self.assertEqual(worker.comparison_session.resources[key], raw)

    def test_quantity_comparison_preserves_full_prefixes_and_feedback_bindings(self):
        before = self.snapshot()
        worker = self.quantity_worker()
        session = worker.comparison_session
        key = "inputs/" + session.index["numerical_resources"]["runs/p0001/prefixes.json"]["name"]
        result = worker.dispatch("target-comparison.compare_quantity", {
            "quantity": "closed_surface_dimension", "observation": key, "prediction": "inputs/interpretation.json"})
        record = json.loads(session.resources[result["resource"]])
        original = json.loads(session.resources[key])
        self.assertEqual([row["q"] for row in record["prefixes"]], [row["q"] for row in original["prefixes"]])
        self.assertTrue(record["targets_selected_category"])
        self.assertEqual(record["predicted_dimension"], 4)
        self.assertEqual(result["hypothesis_analysis"], record["hypothesis_analysis"])
        self.assertFalse(result["hypothesis_analysis"]["finite_gap_resolved"])
        args = comparison_args()
        args["comparisons"][0]["evidence_resources"].append(result["resource"])
        worker.dispatch("target-comparison.assess", args)
        worker.checkpoint()
        reopened = handoff.reopen_comparison(self.root / "comparison")
        self.assertEqual(len(reopened["quantity_files"]), 1)
        handoff.prepare_feedback_task(self.root / "feedback-input", comparison_run=self.root / "comparison")
        _, inputs, _ = read_task(self.root / "feedback-input")
        self.assertIn(session.resources[result["resource"]], inputs.values())
        self.assertEqual(before, self.snapshot())
        with self.assertRaises(WorkerRefused):
            worker.dispatch("target-comparison.compare_quantity", {
                "quantity": "closed_surface_dimension", "observation": key, "prediction": "inputs/interpretation.json"})
        path = self.root / "comparison/comparison" / result["resource"]
        fixture_file(path).write_bytes(b'{}')
        with self.assertRaises(ValueError):
            handoff.reopen_comparison(self.root / "comparison")

    def test_primary_proof_subject_binding_is_distinct_from_identity_and_predictions(self):
        # Transport-only fixtures, not fabricated category/physical evidence.
        self.quantity_worker()
        manifest, inputs, _ = read_task(self.root / "quantity-input", role="target_comparison")
        expected = json.loads(inputs["interpretation.json"])["complete_presentation_reference"]
        for matches in (True, False):
            category = json.loads(inputs["category.json"])
            category["retained_result"] = {"body": {"subject": expected}}
            category["identity_status"] = "not_computed"
            category["construction_context"] = {"subject": expected if matches else {**expected, "sha256": "9"*64}}
            files = {entry["name"]: (entry["kind"], inputs[entry["name"]]) for entry in manifest["files"]}
            files["category.json"] = ("category", json_text(category).encode())
            files["independent.json"] = ("reference", inputs["interpretation.json"])
            index = json.loads(inputs["handoff.json"])
            index["category_binding"] = binding(files["category.json"][1])
            files["handoff.json"] = ("reference", json_text(index).encode())
            task, run = self.root / ("proof-task-" + str(matches)), self.root / ("proof-run-" + str(matches))
            if not matches:
                with self.assertRaisesRegex(ValueError, 'different category input'):
                    freeze_task(task, role="target_comparison", files=files)
                continue
            freeze_task(task, role="target_comparison", files=files)
            worker = Worker(run, "target-comparison", comparison_task=task)
            session = worker.comparison_session
            key = "inputs/" + session.index["numerical_resources"]["runs/p0001/prefixes.json"]["name"]
            request = {"quantity": "closed_surface_dimension", "observation": key,
                       "prediction": "inputs/interpretation.json"}
            if not matches:
                with self.assertRaisesRegex(WorkerRefused, "must bind the selected"):
                    worker.dispatch("target-comparison.compare_quantity", request)
                self.assertEqual(session.ledger["quantity_comparisons"], [])
                # The same data can still describe an explicitly separate hypothesis.
                request["prediction"] = "inputs/independent.json"
            result = worker.dispatch("target-comparison.compare_quantity", request)
            self.assertEqual(json.loads(session.resources[result["resource"]])["targets_selected_category"], matches)

    def test_target_subject_is_invariant_under_report_copies_and_extra_citations(self):
        def prediction(q):
            return {'profile': 'finite-comparison-control@v1', 'status': 'interpreted',
                    'checks': {'transport_control_only': True}, 'limitations': ['No category proof or phase claim.'],
                    'physical_scope': {'type': 'bosonic_unitary_modular'},
                    'derived_data': {'closed_surface_ground_space': {
                        'examples': [{'genus': 1, 'dimension': q}]}}}
        self.quantity_worker(prediction=prediction(2), alternative=prediction(2))
        manifest, inputs, _ = read_task(self.root/'quantity-input', role='target_comparison')
        files = {entry['name']: (entry['kind'], inputs[entry['name']]) for entry in manifest['files']}
        files['target-copy.json'] = ('reference', inputs['interpretation.json'])
        unrelated = json.loads(inputs['alternative.json'])
        unrelated['derived_data'] = prediction(1)['derived_data']
        unrelated['retained_result_reference']['sha256'] = '5'*64
        unrelated['complete_presentation_reference']['sha256'] = '6'*64
        files['unrelated.json'] = ('reference', json_text(unrelated).encode())
        freeze_task(self.root/'alias-input', role='target_comparison', files=files)
        worker = Worker(self.root/'alias-run', 'target-comparison', comparison_task=self.root/'alias-input')
        self.addCleanup(worker.close)
        session = worker.comparison_session
        spectrum = 'inputs/'+session.index['numerical_resources']['runs/p0001/prefixes.json']['name']
        refs = {}
        for name in ('interpretation', 'target-copy', 'alternative', 'unrelated'):
            refs[name] = worker.dispatch('target-comparison.compare_quantity', {
                'quantity': 'closed_surface_dimension', 'observation': spectrum,
                'prediction': 'inputs/'+name+'.json'})['resource']
            self.assertEqual(json.loads(session.resources[refs[name]])['status'], 'compared')
        args = comparison_args(worker)
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['comparisons'][0].update(relation='compatible', target_resources=['inputs/interpretation.json', 'inputs/unrelated.json'])
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
            'target_resources': ['inputs/alternative.json'], 'evidence_resources': [refs['alternative']]})
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                       'comparison_indices': [1], 'result': 'disfavored'}]
        for name in ('interpretation', 'target-copy'):
            args['comparisons'][0]['evidence_resources'] = [refs[name], refs['unrelated']]
            with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                worker.dispatch('target-comparison.assess', args)
        # A real difference in the stated alternative remains comparable.
        args['comparisons'][0]['evidence_resources'] = [refs['target-copy']]
        args['comparisons'][1].update(target_resources=['inputs/unrelated.json'], evidence_resources=[refs['unrelated']])
        args['tested_alternatives'][0]['hypothesis_resource'] = 'inputs/unrelated.json'
        worker.dispatch('target-comparison.assess', args); worker.checkpoint()
        reopened = handoff.reopen_comparison(worker.run_root)
        self.assertEqual(len(reopened['quantity_files']), 4)

    def test_historical_interpretation_can_be_read_without_becoming_a_new_prediction(self):
        from autotqft.realization.tqft_qualification import PredictionSources
        worker = self.quantity_worker()
        root = worker.run_root.parent
        manifest, inputs, _ = read_task(worker.run_root/'comparison/inputs', role='target_comparison')
        files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']}
        files['interpretation.json'] = ('physical_interpretation', inputs.selected('interpretation.json'))
        freeze_task(root/'prev-input', role='target_comparison', files=files)
        earlier = Worker(root/'prev', 'target-comparison', comparison_task=root/'prev-input')
        self.addCleanup(earlier.close)
        session = earlier.comparison_session
        request = {'quantity': 'closed_surface_dimension', 'prediction': 'inputs/interpretation.json',
                   'observation': 'inputs/'+session.index['numerical_resources']['runs/p0001/prefixes.json']['name']}
        with self.assertRaises(WorkerRefused):
            earlier.dispatch('target-comparison.compare_quantity', request)
        with patch.object(PredictionSources, 'read', return_value=json.loads(inputs['interpretation.json'])):
            answer = earlier.dispatch('target-comparison.compare_quantity', request)
        args = comparison_args(earlier)
        args['comparisons'][0]['evidence_resources'].append(answer['resource'])
        earlier.dispatch('target-comparison.assess', args)
        earlier.checkpoint()
        self.assertIn(answer['resource'], handoff.reopen_comparison(earlier.run_root)['quantity_files'])

    def test_cold_comparison_recovers_legacy_ordering_from_the_original_spectrum(self):
        from autotqft.realization import comparison_program
        def prediction(q):
            return {'profile': 'finite-comparison-control@v1', 'status': 'interpreted',
                    'checks': {'transport_control_only': True}, 'limitations': ['No category proof or phase claim.'],
                    'physical_scope': {'type': 'bosonic_unitary_modular'},
                    'derived_data': {'closed_surface_ground_space': {
                        'examples': [{'genus': 1, 'dimension': q}]}}}
        worker = self.quantity_worker(prediction=prediction(2), alternative=prediction(1))
        session = worker.comparison_session
        spectrum = 'inputs/'+session.index['numerical_resources']['runs/p0001/prefixes.json']['name']
        retain = comparison_program._retain_quantity
        def legacy(params, session, result, *args):
            result['hypothesis_analysis'].pop('ordered_prefix_supported', None)
            return retain(params, session, result, *args)
        args = comparison_args(worker)
        args['comparisons'][0]['relation'] = 'compatible'
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
            'target_resources': ['inputs/alternative.json']})
        with patch.object(comparison_program, '_retain_quantity', side_effect=legacy):
            for row in args['comparisons']:
                ref = worker.dispatch('target-comparison.compare_quantity', {
                    'quantity': 'closed_surface_dimension', 'observation': spectrum,
                    'prediction': row['target_resources'][0]})
                self.assertEqual(ref['status'], 'compared')
                row['evidence_resources'] = [ref['resource']]
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                       'comparison_indices': [1], 'result': 'disfavored'}]
        worker.dispatch('target-comparison.assess', args); worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 2)

    def test_no_citation_can_supply_an_unmeasured_exterior_gap(self):
        worker = self.quantity_worker()
        session = worker.comparison_session
        mapping = session.index['numerical_resources']
        spectrum = 'inputs/' + mapping['runs/p0001/prefixes.json']['name']
        request = 'inputs/'+mapping['plans/p0001/request.json']['name']
        with self.assertRaisesRegex(WorkerRefused, 'extracted observation'):
            worker.dispatch('target-comparison.compare_quantity', {
                'quantity': 'chiral_central_charge', 'observation': request,
                'prediction': 'inputs/interpretation.json', 'observation_path': ['model', 'byte_count']})
        args = comparison_args(worker)
        target = args['comparisons'][0]
        target['relation'] = 'compatible'
        args['comparisons'].append({**deepcopy(target), 'target_resources': ['inputs/alternative.json'],
                                    'relation': 'tension'})
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                       'comparison_indices': [1], 'result': 'disfavored'}]
        for row in args['comparisons']:
            answer = worker.dispatch('target-comparison.compare_quantity', {
                'quantity': 'closed_surface_dimension', 'observation': spectrum,
                'prediction': row['target_resources'][0]})
            self.assertEqual(answer['status'], 'observation_unavailable')
            self.assertEqual(answer['hypothesis_analysis']['q'], 4)
            row['evidence_resources'] = [answer['resource']]
        # Includes the experiment request, the unavailable second run, a
        # different numerical file, the analysis and the original spectrum.
        for source, entry in mapping.items():
            with self.subTest(source=source):
                extra = 'inputs/'+entry['name']
                args['comparisons'][1]['evidence_resources'][1:] = [extra]
                with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                    worker.dispatch('target-comparison.assess', args)
                self.assertIsNone(session.ledger['assessment'])
        args['summary']['assessment']['discrimination'] = 'NO_VALID_COMPARISON'
        args['tested_alternatives'][0]['result'] = 'unresolved'
        args['comparisons'][1]['relation'] = 'unresolved'
        worker.dispatch('target-comparison.assess', args)
        worker.checkpoint()
        reopened = handoff.reopen_comparison(worker.run_root)
        self.assertEqual(len(reopened['quantity_files']), 2)
        # A historical exclusion can cite a real request without ever
        # having observed the required fifth level.
        from autotqft.realization.comparison_program import check_retained_discrimination
        stale = deepcopy(reopened['assessment'])
        stale['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        stale['tested_alternatives'][0]['result'] = 'disfavored'
        stale['comparisons'][1].update(relation='tension', evidence_resources=[
            stale['comparisons'][1]['evidence_resources'][0], {'resource': request, **binding(session.resources[request])}])
        with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
            check_retained_discrimination(stale, {k: json.loads(v) for k, v in reopened['quantity_files'].items()},
                                          session.kinds, session.resources)

    def test_equal_coarse_predictions_do_not_distinguish_categories(self):
        worker = self.quantity_worker()
        session = worker.comparison_session
        key = "inputs/" + session.index["numerical_resources"]["runs/p0001/prefixes.json"]["name"]
        results = [worker.dispatch("target-comparison.compare_quantity", {
            "quantity": "closed_surface_dimension", "observation": key, "prediction": prediction})
            for prediction in ("inputs/interpretation.json", "inputs/alternative.json")]
        args = comparison_args()
        args["comparisons"][0].update(relation="compatible", evidence_resources=[results[0]["resource"]])
        args["comparisons"].append({**deepcopy(args["comparisons"][0]), "relation": "tension",
            "target_resources": ["inputs/alternative.json"], "evidence_resources": [results[1]["resource"]]})
        args["summary"]["assessment"]["discrimination"] = "DISTINGUISHES_TARGET_WITHIN_TESTED_SET"
        args["tested_alternatives"] = [{"hypothesis_resource": "inputs/alternative.json",
                                      "comparison_indices": [1], "result": "disfavored"}]
        with self.assertRaisesRegex(WorkerRefused, "Equal measured coarse"):
            worker.dispatch("target-comparison.assess", args)
        args["summary"]["assessment"]["discrimination"] = "COMPATIBLE_WITH_MULTIPLE_HYPOTHESES"
        args["tested_alternatives"][0]["result"] = "not_distinguished"
        args["comparisons"][1]["relation"] = "compatible"
        worker.dispatch("target-comparison.assess", args)
        worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(self.root / "comparison")["assessment"]["quantity_comparisons"]), 2)

    def test_alternative_support_cannot_replace_original_target_assessment(self):
        worker = self.quantity_worker()
        args = comparison_args(worker)
        args['comparisons'][0]['relation'] = 'tension'
        args['summary']['assessment']['direction'] = 'DISFAVORS_TARGET'
        alternative_summary = deepcopy(args['summary'])
        alternative_summary.update(hypothesis='An exploratory alternative low-energy description.',
                                   reasoning='Synthetic assessment control; not a verified alternative TQFT.')
        alternative_summary['assessment']['direction'] = 'SUPPORTS_TARGET'
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'compatible',
                                   'target_resources': ['inputs/alternative.json']})
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
            'comparison_indices': [1], 'result': 'compatible', 'origin': 'post_hoc',
            'summary': alternative_summary}]
        invalid = deepcopy(args)
        invalid['summary']['assessment']['direction'] = 'SUPPORTS_TARGET'
        with self.assertRaisesRegex(WorkerRefused, 'Directional summary'):
            worker.dispatch('target-comparison.assess', invalid)
        invalid = deepcopy(args)
        invalid['tested_alternatives'][0]['summary']['assessment']['direction'] = 'DISFAVORS_TARGET'
        with self.assertRaisesRegex(WorkerRefused, 'Directional summary'):
            worker.dispatch('target-comparison.assess', invalid)
        before = self.snapshot()
        worker.dispatch('target-comparison.assess', args); worker.checkpoint()
        assessment = handoff.reopen_comparison(worker.run_root)['assessment']
        self.assertEqual(assessment['summary'], args['summary'])
        self.assertEqual(assessment['target_comparison_indices'], [0])
        alternative = assessment['tested_alternatives'][0]
        self.assertEqual(alternative['summary'], alternative_summary)
        self.assertEqual(alternative['origin'], 'post_hoc')
        handoff.prepare_feedback_task(self.root/'alternative-feedback', comparison_run=worker.run_root)
        _, inputs, _ = read_task(self.root/'alternative-feedback')
        self.assertEqual(json.loads(inputs['comparison.json'])['tested_alternatives'][0], alternative)
        self.assertEqual(before, self.snapshot())

    def test_shared_comparison_preserves_original_and_alternative_hypotheses(self):
        worker = self.quantity_worker()
        args = comparison_args(worker)
        args['summary']['assessment']['direction'] = 'SUPPORTS_TARGET'
        args['comparisons'][0].update(relation='compatible',
            target_resources=['inputs/interpretation.json', 'inputs/alternative.json'])
        alternative = deepcopy(args['summary'])
        alternative.update(hypothesis='A distinct hypothesis with the same finite prediction.')
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
            'comparison_indices': [0], 'result': 'not_distinguished', 'origin': 'unknown',
            'summary': alternative}]
        worker.dispatch('target-comparison.assess', args); worker.checkpoint()
        assessment = handoff.reopen_comparison(worker.run_root)['assessment']
        self.assertEqual(assessment['target_comparison_indices'], [0])
        self.assertEqual(assessment['tested_alternatives'][0]['comparison_indices'], [0])
        handoff.prepare_feedback_task(self.root/'shared-feedback', comparison_run=worker.run_root)
        _, inputs, _ = read_task(self.root/'shared-feedback')
        self.assertEqual(json.loads(inputs['comparison.json']), assessment)

    def test_numerical_suggestion_remains_a_post_hoc_hypothesis(self):
        worker = self.quantity_worker()
        args = comparison_args(worker)
        analysis = args['comparisons'][0]['evidence_resources'][0]
        summary = deepcopy(args['summary'])
        summary['hypothesis'] = 'Possible alternative suggested by the numerical interpretation.'
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'target_resources': [analysis]})
        args['tested_alternatives'] = [{'hypothesis_resource': analysis, 'comparison_indices': [1],
            'result': 'unresolved', 'origin': 'supplied_before_study', 'summary': summary}]
        with self.assertRaisesRegex(WorkerRefused, 'before the study'):
            worker.dispatch('target-comparison.assess', args)
        args['tested_alternatives'][0]['origin'] = 'post_hoc'
        worker.dispatch('target-comparison.assess', args); worker.checkpoint()
        original = handoff.reopen_comparison(worker.run_root)['assessment']
        self.assertEqual(original['tested_alternatives'][0]['summary'], summary)
        self.assertEqual(original['summary'], args['summary'])

    def test_prepared_hypothesis_can_precede_current_study_without_preceding_history(self):
        physical = self.numerical.numerical_session.document
        history = handoff.study_history(handoff.reopen_numerical(self.numerical.run_root, physical), physical)
        research = {'question': 'Evaluate a hypothesis derived from the retained pilot.', 'target_answers': 'not_supplied',
                    'resources': {'hypothesis.md': {'kind': 'reference',
                        'text': 'A possible mechanism suggested after the original pilot, before this new study.'}}}
        prepare_task(fixture_file(self.root/'proposal/lattice/revisions/r0001/model.json'), self.root/'hypothesis-input',
                     {**self.numerical.numerical_session.policy, 'max_runs': 0}, history=history, research=research)
        numerical = Worker(self.root/'hypothesis-study', 'numerical-study', numerical_task=self.root/'hypothesis-input')
        numerical.dispatch('numerical-study.analyze', {'observations': 'The original evidence remains inconclusive.',
            'limitations': 'Reinterpretation reuses prior data, not an independent confirmation.',
            'next_questions': 'A discriminating new observation remains needed.'})
        numerical.checkpoint()
        worker = self.quantity_worker(numerical_run=numerical.run_root)
        args = comparison_args(worker)
        key = 'inputs/numerical-inputs-research.json'
        summary = deepcopy(args['summary'])
        summary.update(hypothesis='An explicitly supplied exploratory mechanism.',
                       scope='Supplied before the current study; post hoc relative to the original pilot.')
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'target_resources': [key]})
        args['tested_alternatives'] = [{'hypothesis_resource': key, 'comparison_indices': [1],
            'result': 'unresolved', 'origin': 'supplied_before_study', 'summary': summary}]
        historical = 'inputs/numerical-history-s0001-analysis.json'
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'target_resources': [historical]})
        args['tested_alternatives'].append({'hypothesis_resource': historical, 'comparison_indices': [2],
            'result': 'unresolved', 'origin': 'supplied_before_study', 'summary': {
                **summary, 'hypothesis': 'A mechanism proposed in the completed earlier analysis.'}})
        worker.dispatch('target-comparison.assess', args); worker.checkpoint()
        assessment = handoff.reopen_comparison(worker.run_root)['assessment']
        self.assertEqual([item['origin'] for item in assessment['tested_alternatives']],
                         ['supplied_before_study', 'supplied_before_study'])
        self.assertEqual(assessment['tested_alternatives'][0]['summary']['scope'], summary['scope'])
        self.assertEqual(assessment['target_comparison_indices'], [0])

    def test_summary_strong_labels_require_recorded_facts(self):
        self.prepare()
        worker = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        for axis, value in (("direction", "SUPPORTS_TARGET"), ("direction", "DISFAVORS_TARGET"),
            ("direction", "MIXED_EVIDENCE"), ("discrimination", "TARGET_NOT_COMPATIBLE"),
            ("discrimination", "DISTINGUISHES_TARGET_WITHIN_TESTED_SET"),
            ("robustness", "ROBUST_ACROSS_REGISTERED_ANALYSES"),
            ("data_adequacy", "ADEQUATE_FOR_REGISTERED_PROTOCOL")):
            args = comparison_args(); args["summary"]["assessment"][axis] = value
            with self.subTest(axis=axis, value=value), self.assertRaises(WorkerRefused):
                worker.dispatch("target-comparison.assess", args)
        args = comparison_args(); args["registered_analyses"] = ["inputs/blind-analysis.json"]
        with self.assertRaisesRegex(WorkerRefused, "analysis records"):
            worker.dispatch("target-comparison.assess", args)
        worker.dispatch("target-comparison.assess", comparison_args(worker))

    def test_finite_quantity_conditions_uncertainties_and_missingness(self):
        from autotqft.realization.comparison_program import finite_quantity_comparison as compare
        prediction = {"status": "interpreted", "derived_data": {
            "closed_surface_ground_space": {"examples": [{"genus": 1, "dimension": 4}]},
            "topological_entanglement_entropy": {"gamma_nats": {"argument": 2, "log_base": "e"}}}}
        model = {"instance": {"shape": [3, 4], "periodic": [True, True]}}
        spectrum = {"candidate_q": [4], "prefixes": [{"q": 4, "gap_assessment": {
            "spectral_prefix_supported": True, "subspace_supported": True,
            "gap_interval_estimate": [1., 1.], "gap_lower_estimate": 1.}}]}
        self.assertTrue(compare("closed_surface_dimension", prediction, spectrum, model)["hypothesis_analysis"]["finite_gap_resolved"])
        for changed, instance in (({**spectrum, "sector": {}}, model),
            (spectrum, {"instance": {"shape": [3, 4], "periodic": [True, False]}})):
            self.assertFalse(compare("closed_surface_dimension", prediction, changed, instance)["hypothesis_analysis"]["finite_gap_resolved"])
        self.assertTrue(compare("closed_surface_dimension", prediction, {**spectrum, "candidate_q": []}, model)["hypothesis_analysis"]["finite_gap_resolved"])
        self.assertEqual(compare("closed_surface_dimension", {"status": "unsupported"}, spectrum, model)["status"], "prediction_unavailable")
        self.assertEqual(compare("closed_surface_dimension", prediction, spectrum, model, genus=2)["status"], "prediction_unavailable")
        measurement = {"status": "computed", "request": {"kind": "tee"}, "result": {"status": "computed", "states": [
            {"state_index": 1, "gamma_estimate_nats": math.log(2)},
            {"state_index": 2, "gamma_estimate_nats": math.log(2)+.1},
            {"state_index": 3, "gamma_estimate_nats": None}]}}
        result = compare("tee_gamma", prediction, measurement, model)
        self.assertEqual(result['states'][0]['difference_nats'], 0.)
        self.assertAlmostEqual(result['states'][1]['difference_nats'], .1)
        self.assertIsNone(result['states'][2]['difference_nats'])
        self.assertTrue(all('within_stated_numerical_allowance' not in row and
                            'state_error_allowance_nats' not in row for row in result['states']))
        self.assertNotIn('prediction_roundoff_allowance_nats', result)
        historical = deepcopy(measurement)
        historical['result']['state_trace_distance_assumption'] = .5
        for row, error in zip(historical['result']['states'], (0., 10., None)):
            row['state_error_allowance_nats'] = error
        original = deepcopy(historical)
        self.assertEqual(compare('tee_gamma', prediction, historical, model), result)
        self.assertEqual(historical, original)
        gamma = prediction["derived_data"]["topological_entanglement_entropy"]["gamma_nats"]
        gamma["argument"] = {"rat": [2, 1]}
        self.assertEqual(compare("tee_gamma", prediction, measurement, model), result)
        gamma["argument"] = {"rat": [3, 2]}
        self.assertAlmostEqual(compare("tee_gamma", prediction, measurement, model)["predicted_gamma_nats"], math.log(1.5))
        for bad in ([True, 1], [0, 1], [-2, 1], [2, 0], [4, 2], [2.0, 1], [2]):
            gamma["argument"] = {"rat": bad}
            with self.subTest(rational=bad):
                self.assertEqual(compare("tee_gamma", prediction, measurement, model)["status"], "prediction_unavailable")
        prediction["derived_data"]["topological_entanglement_entropy"]["gamma_nats"]["argument"] = {
            "coeffs": [-20, 0, 1], "root_index": 2, "root_order": "real_imag_lex_exact@v1"}
        self.assertAlmostEqual(compare("tee_gamma", prediction, measurement, model)["predicted_gamma_nats"], math.log(2*math.sqrt(5)))
        gamma["argument"] = {"coeffs": [5, 0, -5, 0, 1], "root_index": 4,
                             "root_order": "real_imag_lex_exact@v1"}
        quartic = compare("tee_gamma", prediction, measurement, model)
        self.assertEqual(quartic["status"], "compared")
        self.assertAlmostEqual(quartic["predicted_gamma_nats"], .5*math.log((5+math.sqrt(5))/2))
        self.assertEqual(len(quartic["states"]), len(measurement["result"]["states"]))
        for coefficients, index in (([5, 0, -5, 0, 1], 1), ([-1, 0, 1, 0, 1], 2),
                                    ([5, 0, -5, 0, 1], 0)):
            gamma["argument"] = {"coeffs": coefficients, "root_index": index,
                                 "root_order": "real_imag_lex_exact@v1"}
            self.assertEqual(compare("tee_gamma", prediction, measurement, model)["status"], "prediction_unavailable")
        gamma["argument"] = {"coeffs": [5, 0, -5, 0, 1], "root_index": 4,
                             "root_order": "real_imag_lex_exact@v1"}
        self.assertEqual(compare("tee_gamma", prediction, {**measurement, "status": "unavailable"}, model)["status"], "observation_unavailable")
        with self.assertRaisesRegex(ValueError, "entropy subtraction"):
            compare("tee_gamma", prediction, {**measurement, "request": {"kind": "entanglement"}}, model)

    def test_target_prefix_survives_blind_allocation_without_becoming_a_phase(self):
        from autotqft.realization.comparison_program import finite_quantity_comparison as compare
        from autotqft.realization.spectral_window import screen
        # Complete spectrum of three uncoupled occupation energies .03, .08, 1.
        # This is a finite spectral control, not a topological realization.
        energies = [0., .03, .08, .11, 1., 1.03, 1.08, 1.11]
        summary = {"dimension": len(energies), "energies": energies, "quality": {
            "status": "passed_finite_matrix_checks", "coverage": "complete_unreduced_finite_product_space",
            "ordered_energy_error_estimate": 1e-14}}
        spectrum = screen(summary, {"multiplet_ratio_max": .1})
        self.assertNotIn(4, spectrum["candidate_q"])
        before = deepcopy(spectrum)
        prediction = {"status": "interpreted", "derived_data": {
            "closed_surface_ground_space": {"examples": [{"genus": 1, "dimension": 4}]}}}
        model = {"instance": {"shape": [2, 2], "periodic": [True, True]}}
        result = compare("closed_surface_dimension", prediction, spectrum, model)
        view = result["hypothesis_analysis"]
        self.assertEqual(len(result["prefixes"]), len(energies))
        self.assertFalse(result["prefixes"][3]["blind_screen_candidate"])
        self.assertEqual(view["status"], "finite_spectral_estimates_available")
        self.assertAlmostEqual(view["returned_internal_splitting"], .11)
        self.assertAlmostEqual(view["returned_exterior_gap"], .89)
        self.assertTrue(view["finite_gap_resolved"])
        self.assertFalse(view["blind_screen_candidate"])
        self.assertFalse(view["subspace_supported"])
        self.assertIsNone(view["ground_state_degeneracy"])
        self.assertIsNone(view["bulk_gap"])
        self.assertEqual(spectrum, before)

        unknown = deepcopy(spectrum)
        del unknown['candidate_q']
        for selection in ('absent', None):
            if selection is None:
                unknown['candidate_q'] = None
            unselected = compare('closed_surface_dimension', prediction, unknown, model)
            self.assertIsNone(unselected['hypothesis_analysis']['blind_screen_candidate'])
            self.assertTrue(all(row['blind_screen_candidate'] is None for row in unselected['prefixes']))
            self.assertTrue(unselected['hypothesis_analysis']['finite_gap_resolved'])

        for q, expected in ((2, "finite_spectral_estimates_available"),
                            (8, "exterior_gap_unavailable"), (9, "prefix_not_returned")):
            changed = deepcopy(prediction)
            changed["derived_data"]["closed_surface_ground_space"]["examples"][0]["dimension"] = q
            other = compare("closed_surface_dimension", changed, spectrum, model)["hypothesis_analysis"]
            self.assertEqual(other["status"], expected)
            self.assertIsNone(other["ground_state_degeneracy"])
            if q >= 8:
                self.assertFalse(other["finite_gap_resolved"])

    def test_legacy_complete_spectrum_intervals_preserve_original_evidence_and_limits(self):
        from autotqft.realization.comparison_program import finite_quantity_comparison as compare
        from autotqft.realization.dense_reference import spectral_prefixes
        from autotqft.realization.spectral_window import screen
        summary = {"method": "numpy.linalg.eigh_complete_dense_reference", "dimension": 8,
            "energies": [0., .03, .08, .11, 1., 1.03, 1.08, 1.11], "quality": {
                "status": "passed_finite_matrix_checks", "coverage": "complete_unreduced_finite_product_space",
                "ordered_energy_error_estimate": 1e-14}}
        old = spectral_prefixes(summary)
        before = deepcopy((summary, old))
        prediction = {"status": "interpreted", "derived_data": {
            "closed_surface_ground_space": {"examples": [{"genus": 1, "dimension": 4}]}}}
        model = {"instance": {"shape": [2, 2], "periodic": [True, True]}}
        def view(observation=old, source=summary, instance=model):
            return compare("closed_surface_dimension", prediction, observation, instance,
                           numerical_summary=source)["hypothesis_analysis"]
        result = view()
        self.assertEqual(result["status"], "finite_spectral_estimates_available")
        self.assertTrue(result["finite_gap_resolved"])
        self.assertAlmostEqual(result["returned_exterior_gap"], .89)
        from autotqft.realization.comparison_program import _dimension_evidence
        raw, source = json_text(old).encode(), json_text(summary).encode()
        ref = {'resource': 'runs/p0001/summary.json', **binding(source)}
        prefix = {'resource': 'runs/p0001/prefixes.json', **binding(raw)}
        inputs = {'inputs/summary.json': source, 'inputs/prefixes.json': raw,
                  'inputs/handoff.json': json_text({'numerical_resources': {
                      ref['resource']: {'name': 'summary.json'}, prefix['resource']: {'name': 'prefixes.json'}}}).encode()}
        historical = {k: v for k, v in result.items() if k != 'ordered_prefix_supported'}
        for plan in (None, 'p0001'):
            stem = '' if plan is None else plan + ':'
            saved = {'predicted_dimension': 4, 'data_dependencies': {stem+'summary': ref, stem+'prefixes': prefix}}
            if plan:
                saved['hypothesis_series'] = [{'plan': plan, 'hypothesis_analysis': historical}]
            else:
                saved['hypothesis_analysis'] = historical
            self.assertEqual(_dimension_evidence(saved, inputs), {plan: 4})
            self.assertEqual(_dimension_evidence(saved, {**inputs, 'inputs/summary.json': b'{}'}), {})
            self.assertEqual(_dimension_evidence({**saved, 'spin_surface': {'parity': 'even'}}, inputs), {})
        self.assertLess(result["gap_interval_estimate"][0], .89)
        self.assertGreater(result["gap_interval_estimate"][1], .89)
        self.assertEqual(result["gap_assessment_source"], "derived_from_bound_complete_spectrum_summary")
        self.assertIsNone(result["blind_screen_candidate"])
        self.assertFalse(result["subspace_supported"])
        self.assertIsNone(result["ground_state_degeneracy"])
        self.assertIsNone(result["bulk_gap"])
        self.assertEqual((summary, old), before)
        for source in (None, {**summary, "method": "unknown_partial_solver"}):
            self.assertEqual(view(source=source)["status"], "ordered_spectrum_unresolved")
        self.assertEqual(view({**old, "sector": {}})["status"], "global_sector_ordering_unavailable")
        self.assertFalse(view(instance={"instance": {"shape": [2, 2], "periodic": [True, False]}})["finite_gap_resolved"])
        for quality in ({"coverage": "unresolved"}, {"status": "failed"},
                        {"ordered_energy_error_estimate": -1.}):
            with self.assertRaisesRegex(ValueError, "qualified complete-spectrum"):
                view(source={**summary, "quality": {**summary["quality"], **quality}})
        for changed in ({**summary, "dimension": 7},
                        {**summary, "energies": list(reversed(summary["energies"]))}):
            with self.assertRaisesRegex(ValueError, "qualified complete-spectrum"):
                view(source=changed)
        stale = deepcopy(old)
        stale["prefixes"][3]["exterior_gap"] += .01
        for changed in (stale, {**old, "prefixes": old["prefixes"][:-1]},
                        {**old, "prefixes": list(reversed(old["prefixes"]))}):
            with self.assertRaisesRegex(ValueError, "does not match"):
                view(changed)
        with self.assertRaisesRegex(ValueError, "does not match"):
            view(source={**summary, "quality": {**summary["quality"], "ordered_energy_error_estimate": .01}})
        modern = screen(summary, {"multiplet_ratio_max": .1})
        modern["prefixes"][3]["gap_assessment"] = {"spectral_prefix_supported": False}
        self.assertEqual(view(modern)["status"], "ordered_spectrum_unresolved")
        self.assertNotIn("gap_assessment_source", view(modern))
        for q, status in ((1, "finite_spectral_estimates_available"), (8, "exterior_gap_unavailable")):
            prediction["derived_data"]["closed_surface_ground_space"]["examples"][0]["dimension"] = q
            result = view()
            self.assertEqual(result["status"], status)
            if q == 1:
                self.assertEqual(result["splitting_interval_estimate"], [0., 0.])
            else:
                self.assertFalse(result["finite_gap_resolved"])
        prediction["derived_data"]["closed_surface_ground_space"]["examples"][0]["dimension"] = 4
        unresolved = {**summary, "quality": {**summary["quality"], "ordered_energy_error_estimate": .5}}
        self.assertFalse(view(spectral_prefixes(unresolved), unresolved)["finite_gap_resolved"])

    def test_entropy_comparison_reaches_shared_reader_without_becoming_a_spectrum(self):
        numerical = Worker(self.root/'entropy-run', 'numerical-study', numerical_task=self.root/'numerical-input')
        call = lambda verb, **params: numerical.dispatch('numerical-study.'+verb, params)
        p = call('create_experiment', shape=[2, 1], reason='Small shared-consumer entropy control.')['experiment_id']
        call('run', experiment_id=p)
        m = call('measure', experiment_id=p, kind='entanglement', qs=[1], regions=[[0], [0, 1]],
                 memory_bytes=2**28, reason='Two finite cuts.')
        ref = call('compare_measurements', quantity='entropy_nats', comparison='region',
                   samples=[{'measurement': m['resource'], 'state_index': 1, 'region_index': i} for i in (0, 1)],
                   correspondence='Same saved state, different physical regions.', reason='Do not infer a ground-space dimension.')
        from autotqft.lattice.model import interpret
        model = interpret(numerical.numerical_session.document)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if space.matrix(k) == space.matrix(k).H)
        operators = [{'factor_index': 0, 'operator': name}]
        moments = call('measure', experiment_id=p, kind='products', qs=[1], correlation_operators=operators,
                       memory_bytes=2**28, reason='Finite onsite moments for shared-reader correlation scope.')
        correlation = call('analyze_correlations', measurement=moments['resource'], operators=operators,
            state={'state_index': 1}, momenta=[[0., 0.]], memory_bytes=2**28,
            reason='A finite structure factor does not supply a ground-space dimension.')
        call('analyze', observations='Retained finite entropies.', limitations='No spectrum or TEE from this comparison.',
             next_questions='Inspect geometry dependence.')
        numerical.checkpoint()
        from autotqft.realization import research_report
        report = research_report.numerical_report(numerical.run_root, base=self.root)
        comparison_line = next(line for line in report.splitlines() if ref['resource'] in line)
        self.assertIn('retained entropy comparison', comparison_line)
        self.assertIn(m['resource'], comparison_line)
        self.assertIn('state\\_index', comparison_line)
        self.assertIn('region\\_index', comparison_line)
        self.assertNotIn('all returned', comparison_line)
        self.assertNotIn('plans None', comparison_line)
        correlation_line = next(line for line in report.splitlines() if correlation['resource'] in line)
        self.assertIn('retained correlation analysis', correlation_line)
        self.assertIn(moments['resource'], correlation_line)
        self.assertIn('state\\_index', correlation_line)
        self.assertIn('onsite operators', correlation_line)
        self.assertIn('reciprocal fractions', correlation_line)
        self.assertNotIn('all returned', correlation_line)
        self.assertNotIn('plans None', correlation_line)
        worker = self.quantity_worker(numerical_run=numerical.run_root)
        for selected in (ref, correlation):
            key = 'inputs/'+worker.comparison_session.index['numerical_resources'][selected['resource']]['name']
            with self.assertRaisesRegex(WorkerRefused, 'not ED spectral evidence'):
                worker.dispatch('target-comparison.compare_quantity', {'quantity': 'closed_surface_dimension',
                    'prediction': 'inputs/interpretation.json', 'observation': key})

    def test_resolved_parity_and_combined_spectra_measure_different_gaps(self):
        model = self.root/'proposal/lattice/revisions/r0001/model.json'
        prepare_task(fixture_file(model), self.root/'parity-input',
                     {'max_dimension': 16, 'max_cells': 2, 'max_runs': 4, 'memory_bytes': 2**30,
                      'quality_tolerance': 1e-9})
        numerical = Worker(self.root/'parity', 'numerical-study', numerical_task=self.root/'parity-input')
        self.addCleanup(numerical.close)
        for sign in (1, -1):
            sector = {'charges': [{'kind': 'product', 'local_values': [[1, -1]]*4}], 'label': [sign]}
            plan = numerical.dispatch('numerical-study.create_experiment',
                {'shape': [2, 1], 'reason': 'One complete product grading.', 'sector': sector})
            numerical.dispatch('numerical-study.run', {'experiment_id': plan['experiment_id']})
        union = numerical.dispatch('numerical-study.compare_sectors', {
            'experiment_ids': ['p0001', 'p0002'], 'qs': [1, 2], 'reason': 'Both eigenvalues of the grading.'})
        momenta = []
        for k in (0, 1):
            sector = {'charges': [{'kind': 'product', 'local_values': [[1, -1]]*4}], 'label': [1],
                      'translation': {'axes': [0], 'momenta': [k]}}
            plan = numerical.dispatch('numerical-study.create_experiment',
                {'shape': [2, 1], 'reason': 'One momentum in the even sector.', 'sector': sector})
            momenta.append(plan['experiment_id'])
            numerical.dispatch('numerical-study.run', {'experiment_id': momenta[-1]})
        even = numerical.dispatch('numerical-study.compare_sectors', {
            'experiment_ids': momenta, 'charge_label': [1], 'qs': [1], 'reason': 'All even momenta.'})
        numerical.dispatch('numerical-study.analyze', {'observations': 'Two complete parity spectra.',
            'limitations': 'Conditional parity assignment.', 'next_questions': 'Check the selected gaps.'})
        numerical.checkpoint()
        prediction = {'profile': 'explicit-torus-control', 'status': 'interpreted',
            'physical_scope': {'type': 'fermionic_spin_torus'}, 'checks': {'control': True},
            'limitations': ['Conditional dimensions for a finite spectral test.'],
            'derived_data': {'genus': 1, 'spin_convention': '11=R-R', 'surface_assumptions': 'Torus',
                'sectors': {'11': {'dimensions': {'even': 1, 'odd': 1, 'total': 2}}}}}
        worker = self.quantity_worker(numerical.run_root, prediction)
        session = worker.comparison_session
        def compare(source, parity, **mapping):
            return worker.dispatch('target-comparison.compare_quantity', {
                'quantity': 'closed_surface_dimension', 'prediction': 'inputs/interpretation.json',
                'observation': 'inputs/'+session.index['numerical_resources'][source]['name'],
                'spin_surface': {'sector': '11', 'parity': parity, **mapping,
                                 'physical_interpretation': 'Number parity of the occupied orbitals.'}})
        # The two cells have energies 0,2,5,10. The lowest even excitation
        # has one occupied orbital of energy 2 in each cell. The two lowest
        # odd states are degenerate. Ordering all levels gives a third gap.
        for index, parity, gap in ((1, 'even', 4.), (2, 'odd', 0.)):
            prefix = 'runs/p%04d/prefixes.json' % index
            correct = compare(prefix, parity, even_product_eigenvalue=1)
            self.assertEqual(correct['status'], 'compared')
            self.assertAlmostEqual(correct['hypothesis_analysis']['returned_exterior_gap'], gap)
            for wrong in (compare(prefix, parity), compare(prefix, 'total'),
                          compare(prefix, parity, even_product_eigenvalue=-1),
                          compare(union['resource'], parity, even_product_eigenvalue=1)):
                self.assertEqual(wrong['status'], 'observation_unavailable')
                self.assertIsNone(wrong['hypothesis_analysis']['gap_interval_estimate'])
        self.assertEqual(compare(union['resource'], 'total')['status'], 'compared')
        restricted = compare('runs/'+momenta[0]+'/prefixes.json', 'even', even_product_eigenvalue=1)
        self.assertEqual(restricted['status'], 'observation_unavailable')
        combined = compare(even['resource'], 'even', even_product_eigenvalue=1)
        self.assertEqual(combined['status'], 'compared')
        self.assertAlmostEqual(combined['hypothesis_analysis']['returned_exterior_gap'], 4.)
        self.assertEqual(compare(even['resource'], 'total')['status'], 'observation_unavailable')
        worker.dispatch('target-comparison.assess', comparison_args(worker))
        worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 14)

    def test_one_spectrum_has_the_same_identity_in_a_size_series_and_a_single_comparison(self):
        numerical = Worker(self.root/'series', 'numerical-study', numerical_task=self.root/'numerical-input')
        self.addCleanup(numerical.close)
        for shape in ([1, 1], [2, 1]):
            plan = numerical.dispatch('numerical-study.create_experiment', {'shape': shape, 'reason': 'Two sizes.'})
            numerical.dispatch('numerical-study.run', {'experiment_id': plan['experiment_id']})
        series = numerical.dispatch('numerical-study.compare_sizes', {
            'experiment_ids': ['p0001', 'p0002'], 'qs': [1], 'reason': 'Retain the exact spectra.'})
        numerical.dispatch('numerical-study.analyze', {'observations': 'Two complete spectra.',
            'limitations': 'Finite control.', 'next_questions': 'Compare the original prefixes.'})
        numerical.checkpoint()
        def theory(q):
            return {'profile': 'explicit-dimension-control', 'status': 'interpreted',
                    'physical_scope': {'genus': 1}, 'checks': {'control': True},
                    'limitations': ['Two competing finite multiplicity hypotheses.'],
                    'derived_data': {'closed_surface_ground_space': {'examples': [{'genus': 1, 'dimension': q}]}}}
        worker = self.quantity_worker(numerical.run_root, theory(2), alternative=theory(3))
        session = worker.comparison_session
        def compare(prediction, resource):
            result = worker.dispatch('target-comparison.compare_quantity', {
                'quantity': 'closed_surface_dimension', 'prediction': prediction,
                'observation': 'inputs/'+session.index['numerical_resources'][resource]['name']})
            self.assertEqual(result['status'], 'compared')
            return result['resource']
        single = 'runs/p0001/prefixes.json'
        inputs = ['inputs/interpretation.json', 'inputs/alternative.json']
        args = comparison_args(worker)
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['tested_alternatives'] = [{'hypothesis_resource': inputs[1],
                                       'comparison_indices': [1], 'result': 'disfavored'}]
        args['comparisons'][0].update(relation='compatible', evidence_resources=[compare(inputs[0], series['resource'])])
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
            'target_resources': [inputs[1]], 'evidence_resources': [compare(inputs[1], single)]})
        # A citation of the right calculation for the wrong theory cannot substitute.
        crossed = deepcopy(args)
        for row, other in zip(crossed['comparisons'], reversed(args['comparisons'])):
            row['evidence_resources'] = other['evidence_resources']
        with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
            worker.dispatch('target-comparison.assess', crossed)
        worker.dispatch('target-comparison.assess', args)
        worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 2)

    def test_legacy_single_and_size_comparison_use_bound_summaries(self):
        from autotqft.realization.dense_reference import spectral_prefixes
        numerical = Worker(self.root / "legacy-run", "numerical-study", numerical_task=self.root / "numerical-input")
        # Retain a real tiny dense computation in the earlier catalogue format.
        with patch.object(numerical_program.spectral_window, "screen",
                          side_effect=lambda summary, *a, **k: spectral_prefixes(summary)):
            for shape in ([1, 1], [2, 1]):
                experiment_id = numerical.dispatch("numerical-study.create_experiment", {"shape": shape, "reason": "Legacy dense reader control."})
                numerical.dispatch("numerical-study.run", {"experiment_id": experiment_id["experiment_id"]})
        sizes = numerical.dispatch("numerical-study.compare_sizes", {
            "experiment_ids": ["p0001", "p0002"], "qs": [1], "reason": "Keep original legacy evidence."})
        numerical.dispatch("numerical-study.analyze", {"observations": "Two complete tiny spectra.",
            "limitations": "No state precision or phase claim.", "next_questions": "Read their finite intervals."})
        numerical.checkpoint()
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root / "legacy-run") }
        worker = self.quantity_worker(numerical_run=self.root / "legacy-run")
        session = worker.comparison_session
        for resource in ("runs/p0002/prefixes.json", sizes["resource"]):
            key = "inputs/" + session.index["numerical_resources"][resource]["name"]
            result = worker.dispatch("target-comparison.compare_quantity", {
                "quantity": "closed_surface_dimension", "observation": key, "prediction": "inputs/interpretation.json"})
            record = json.loads(session.resources[result["resource"]])
            view = (record["hypothesis_analysis"] if "hypothesis_analysis" in record else
                    record["hypothesis_series"][1]["hypothesis_analysis"])
            self.assertEqual(view["status"], "finite_spectral_estimates_available")
            self.assertIsNone(view["blind_screen_candidate"])
            self.assertFalse(view["subspace_supported"])
            self.assertTrue(any(ref["resource"] == "runs/p0002/spectrum.json"
                                for ref in record["data_dependencies"].values()))
        worker.dispatch("target-comparison.assess", comparison_args())
        worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(self.root / "comparison")["quantity_files"]), 2)
        self.assertEqual(original, {p: fixture_file(p).read_bytes() for p in original})

    def sector_union_study(self, *, fixed_charge=False):
        """Retain small actual charge partitions for the comparison consumer."""
        from itertools import product
        model = self.root / 'proposal/lattice/revisions/r0001/model.json'
        prepare_task(fixture_file(model), self.root / 'union-input',
            {'max_dimension': 64, 'max_cells': 8, 'max_runs': 8, 'memory_bytes': 2**30,
             'quality_tolerance': 1e-9})
        numerical = Worker(self.root / 'union-run', 'numerical-study', numerical_task=self.root / 'union-input')
        def call(method, **params):
            return numerical.dispatch('numerical-study.' + method, params)
        anchors, unions, plans_by_size = [], {}, []
        for cells in ((2, 3) if fixed_charge else (1, 2)):
            charges = [{'kind': 'sum', 'local_values': [[0, 1]] * (2*cells)}]
            selections = ([{'charges': charges, 'label': [cells],
                            'translation': {'axes': [0], 'momenta': [k]}} for k in range(cells)]
                          if fixed_charge else [{'charges': charges, 'label': [n]} for n in range(2*cells+1)])
            experiment_ids = []
            for sector in selections:
                experiment_id = call('create_experiment', shape=[cells, 1], sector=sector,
                            reason='Small disjoint physical partition for a retained comparison.')['experiment_id']
                self.assertEqual(call('run', experiment_id=experiment_id)['status'], 'computed')
                experiment_ids.append(experiment_id)
            union = call('compare_sectors', experiment_ids=experiment_ids, qs=[1, 4], memory_bytes=2**30,
                         reason='Retain both prefix questions with their original coverage.',
                         **({'charge_label': [cells]} if fixed_charge else {}))
            if not fixed_charge:
                # Independent full spectrum of cells with energies 0, 2, 5, 10.
                record = json.loads(numerical.numerical_session.resources[union['resource']])['result']
                reference = sorted(map(sum, product((0, 2, 5, 10), repeat=cells)))
                self.assertEqual(record['total_returned_count'], len(reference))
                self.assertEqual([row['energy'] for row in record['levels']],
                                 reference[:len(record['levels'])])
            anchors.append(experiment_ids[-1]); unions[experiment_ids[-1]] = union['resource']; plans_by_size.append(experiment_ids)
        sizes = [call('compare_sizes', sector_analyses=list(unions.values()), qs=[1],
                      reason='The size view selects q=1; the original unions also retain q=4.')]
        if not fixed_charge:
            partial = call('compare_sectors', experiment_ids=plans_by_size[-1][1:], qs=[1, 4], memory_bytes=2**30,
                           reason='Omit the vacuum sector without assuming its energy ordering.')
            sizes.append(call('compare_sizes',
                sector_analyses=list({**unions, anchors[-1]: partial['resource']}.values()), qs=[1, 4],
                reason='Preserve incomplete coverage at the second size.'))
            narrow = {anchor: call('compare_sectors', experiment_ids=experiment_ids, qs=[1], memory_bytes=2**30,
                                   reason='Retain only q=1 in this separate union.')['resource']
                      for anchor, experiment_ids in zip(anchors, plans_by_size)}
            sizes.append(call('compare_sizes', sector_analyses=list(narrow.values()), qs=[1],
                              reason='An unretained q=4 must remain unavailable.'))
            unreturned = {anchor: call('compare_sectors', experiment_ids=experiment_ids[-1:], qs=[1, 4], memory_bytes=2**30,
                                       reason='Request q=4 while only one state was returned.')['resource']
                          for anchor, experiment_ids in zip(anchors, plans_by_size)}
            sizes.append(call('compare_sizes', sector_analyses=list(unreturned.values()), qs=[1, 4],
                              reason='Preserve insufficient returned states as a numerical nonresult.'))
            with self.assertRaises(WorkerRefused):
                call('compare_sizes',
                     sector_analyses=[unions[anchors[0]] for p in anchors],
                     reason='A different size cannot reuse the first size union.')
        call('analyze', observations='Scoped complete, partial or fixed-charge spectra.',
             limitations='Finite interface controls, no physical ground-manifold identification.',
             next_questions='Preserve the selected union in downstream comparison.')
        numerical.checkpoint()
        return numerical, anchors, unions, sizes

    def test_target_size_comparison_uses_bound_unions_and_history_without_ed(self):
        from autotqft.realization import dense_reference, low_energy, matrix_free
        numerical, anchors, unions, sizes = self.sector_union_study()
        physical = numerical.numerical_session.document
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(numerical.run_root) }
        with patch.object(dense_reference, 'solve', side_effect=AssertionError('No repeated ED')), \
             patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('No repeated sector ED')), \
             patch.object(matrix_free, 'compile_hamiltonian', side_effect=AssertionError('No H construction')):
            history = handoff.blind_history(handoff.reopen_numerical(numerical.run_root, physical), physical)
            prepare_task(fixture_file(self.root / 'proposal/lattice/revisions/r0001/model.json'), self.root / 'union-history-input',
                numerical.numerical_session.policy, history=history, history_run=numerical.run_root)
            continued = Worker(self.root / 'union-history', 'numerical-study', numerical_task=self.root / 'union-history-input')
            prefix = 'history/s0001/'
            # A current identifier collides with an original plan, but is not its spectrum.
            continued.dispatch('numerical-study.create_experiment', {'shape': [3, 1], 'reason': 'Uncomputed current plan control.'})
            joined = continued.dispatch('numerical-study.compare_sizes', {
                'sector_analyses': [prefix+r for r in unions.values()],
                'qs': [1], 'reason': 'Reuse original complete unions without a new solve.'})
            continued.dispatch('numerical-study.analyze', {'observations': 'Original unions and an uncomputed plan.',
                'limitations': 'No new numerical evidence.', 'next_questions': 'Compare only retained scope.'})
            continued.checkpoint()
            worker = self.quantity_worker(numerical_run=continued.run_root)
            session = worker.comparison_session
            keys = [prefix+r['resource'] for r in sizes] + [joined['resource']]
            for key, expected in zip(keys, ('finite_spectral_estimates_available', 'ordered_spectrum_unresolved',
                                           'prefix_not_returned', 'prefix_not_returned',
                                           'finite_spectral_estimates_available')):
                result = worker.dispatch('target-comparison.compare_quantity', {
                    'quantity': 'closed_surface_dimension', 'prediction': 'inputs/interpretation.json',
                    'observation': 'inputs/'+session.index['numerical_resources'][key]['name']})
                value = json.loads(session.resources[result['resource']])
                point = value['hypothesis_series'][-1]
                view = point['hypothesis_analysis']
                self.assertEqual(view['status'], expected)
                self.assertEqual(point['plan'], value['original_size_request']['sector_analyses'][-1]
                                 if key == joined['resource'] else prefix+json.loads(
                                     numerical.numerical_session.resources[key.removeprefix(prefix)])['request']['sector_analyses'][-1])
                self.assertEqual(view['sector']['physical_full_dimension'], 16)
                self.assertEqual(view['sector']['scoped_dimension'], 16)
                self.assertEqual(view['prefix_basis'], 'compared_sector_union')
                if expected == 'finite_spectral_estimates_available':
                    self.assertAlmostEqual(view['returned_exterior_gap'], 1.)
                    self.assertAlmostEqual(view['returned_internal_splitting'], 4.)
                    self.assertTrue(view['finite_gap_resolved'])
                    self.assertLessEqual(view['gap_interval_estimate'][0], 1.)
                    self.assertGreaterEqual(view['gap_interval_estimate'][1], 1.)
                else:
                    self.assertFalse(view['finite_gap_resolved'])
                if key == keys[-2]:
                    self.assertIsNone(view['returned_exterior_gap'])
                    self.assertIsNone(view['returned_internal_splitting'])
                    self.assertIsNone(view['gap_interval_estimate'])
                    self.assertEqual(view['sector']['unresolved_dimension'], 15)
                self.assertIsNone(value['ground_state_degeneracy']); self.assertIsNone(value['bulk_gap'])
                dependencies = value['data_dependencies']
                union_ref = dependencies[point['plan']+':sector_analysis']
                self.assertTrue(union_ref['resource'].startswith(prefix+'sector-analyses/'))
                self.assertNotIn(prefix+anchors[-1]+':prefixes', dependencies)
                if key in (keys[0], keys[-1]):
                    self.assertEqual(union_ref['resource'], prefix+unions[anchors[-1]])
            worker.dispatch('target-comparison.assess', comparison_args(worker)); worker.checkpoint()
            self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 5)
        self.assertEqual(original, {p: fixture_file(p).read_bytes() for p in original})

    def test_target_size_comparison_composes_experiments_and_historical_unions(self):
        numerical, _, _, sizes = self.sector_union_study()
        physical = numerical.numerical_session.document
        history = handoff.blind_history(handoff.reopen_numerical(numerical.run_root, physical), physical)
        prepare_task(fixture_file(self.root / 'proposal/lattice/revisions/r0001/model.json'), self.root / 'mixed-input',
            numerical.numerical_session.policy, history=history, history_run=numerical.run_root)
        continued = Worker(self.root / 'mixed-run', 'numerical-study', numerical_task=self.root / 'mixed-input')
        call = lambda verb, **params: continued.dispatch('numerical-study.'+verb, params)
        direct = call('create_experiment', shape=[1, 1], reason='Complete small physical space.')['experiment_id']
        self.assertEqual(call('run', experiment_id=direct)['status'], 'computed')
        unavailable = call('create_experiment', shape=[9, 9], reason='Retain an uncomputed instance.')['experiment_id']
        comparisons = []
        for size in sizes:
            original = json.loads(numerical.numerical_session.resources[size['resource']])
            union = 'history/s0001/'+original['request']['sector_analyses'][-1]
            compared = call('compare_sizes', experiment_ids=[direct, unavailable], sector_analyses=[union], qs=[1],
                reason='Combine an ordinary spectrum and a historical union without changing their coverage.')
            comparisons.append((compared['resource'], union))
        call('analyze', observations='Mixed source types at distinct physical sizes.',
             limitations='No fit, ground manifold or phase claim.', next_questions='Preserve every source downstream.')
        continued.checkpoint()
        protected = {p: fixture_file(p).read_bytes() for p in fixture_tree(continued.run_root) }
        from autotqft.realization import dense_reference, low_energy
        with patch.object(dense_reference, 'solve', side_effect=AssertionError('No repeated ED')), \
             patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('No repeated sector ED')):
            worker = self.quantity_worker(numerical_run=continued.run_root)
            session = worker.comparison_session
            for (resource, union), expected in zip(comparisons,
                    ('finite_spectral_estimates_available', 'ordered_spectrum_unresolved',
                     'prefix_not_returned', 'prefix_not_returned')):
                result = worker.dispatch('target-comparison.compare_quantity', {
                    'quantity': 'closed_surface_dimension', 'prediction': 'inputs/interpretation.json',
                    'observation': 'inputs/'+session.index['numerical_resources'][resource]['name']})
                record = json.loads(session.resources[result['resource']])
                points = record['hypothesis_series']
                self.assertEqual([p['plan'] for p in points], [direct, unavailable, union])
                self.assertEqual(points[0]['availability'], 'ready')
                self.assertAlmostEqual(points[0]['hypothesis_analysis']['returned_internal_splitting'], 10.)
                self.assertEqual(points[1]['run_status'], 'not_run')
                self.assertNotEqual(points[1]['availability'], 'ready')
                self.assertEqual(points[2]['availability'], 'retained_sector_union')
                self.assertEqual(points[2]['hypothesis_analysis']['status'], expected)
                if expected == 'finite_spectral_estimates_available':
                    self.assertAlmostEqual(points[2]['hypothesis_analysis']['returned_exterior_gap'], 1.)
                    self.assertAlmostEqual(points[2]['hypothesis_analysis']['returned_internal_splitting'], 4.)
                else:
                    self.assertFalse(points[2]['hypothesis_analysis']['finite_gap_resolved'])
                deps = record['data_dependencies']
                self.assertEqual(deps[direct+':prefixes']['resource'], 'runs/'+direct+'/prefixes.json')
                self.assertEqual(deps[union+':sector_analysis']['resource'], union)
                self.assertIsNone(record['bulk_gap']); self.assertIsNone(record['ground_state_degeneracy'])
            worker.dispatch('target-comparison.assess', comparison_args(worker)); worker.checkpoint()
            self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 4)
        self.assertEqual(protected, {p: fixture_file(p).read_bytes() for p in protected})

    def test_target_size_comparison_keeps_complete_fixed_charge_unions_restricted(self):
        numerical, anchors, unions, sizes = self.sector_union_study(fixed_charge=True)
        worker = self.quantity_worker(numerical_run=numerical.run_root)
        session = worker.comparison_session
        result = worker.dispatch('target-comparison.compare_quantity', {
            'quantity': 'closed_surface_dimension', 'prediction': 'inputs/interpretation.json',
            'observation': 'inputs/'+session.index['numerical_resources'][sizes[0]['resource']]['name']})
        value = json.loads(session.resources[result['resource']])
        for point, anchor, full, scoped in zip(value['hypothesis_series'], anchors, (16, 64), (6, 20)):
            view = point['hypothesis_analysis']
            self.assertEqual(view['status'], 'global_sector_ordering_unavailable')
            self.assertEqual(view['prefix_basis'], 'compared_sector_union')
            self.assertEqual(view['sector']['physical_full_dimension'], full)
            self.assertEqual(view['sector']['scoped_dimension'], scoped)
            self.assertFalse(view['finite_gap_resolved'])
            self.assertEqual(value['data_dependencies'][unions[anchor]+':sector_analysis']['resource'], unions[anchor])
        worker.dispatch('target-comparison.assess', comparison_args(worker)); worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(worker.run_root)['quantity_files']), 1)

    def test_hypothesis_gap_keeps_coverage_sector_geometry_and_cluster_limits(self):
        from autotqft.realization.comparison_program import spectral_hypothesis
        spectrum = {"candidate_q": [], "prefixes": [{"q": 4, "splitting": .1, "exterior_gap": .9,
            "gap_assessment": {"spectral_prefix_supported": True, "subspace_supported": False,
                "gap_interval_estimate": [.899, .901], "splitting_interval_estimate": [.099, .101]}}]}
        changed = deepcopy(spectrum)
        changed["prefixes"][0]["gap_assessment"].update(spectral_prefix_supported=False,
                                                     gap_interval_estimate=[0., .901])
        for observation, geometry, expected in (
            (changed, True, "ordered_spectrum_unresolved"),
            ({**spectrum, "sector": {}}, True, "global_sector_ordering_unavailable"),
            (spectrum, False, "geometry_unsupported")):
            view = spectral_hypothesis(4, observation, geometry_supported=geometry)
            self.assertEqual(view["status"], expected)
            self.assertFalse(view["finite_gap_resolved"])
        cut = deepcopy(spectrum)
        cut["prefixes"][0].update(exterior_gap=0.)
        cut["prefixes"][0]["gap_assessment"]["gap_interval_estimate"] = [0., 1e-14]
        self.assertFalse(spectral_hypothesis(4, cut, geometry_supported=True)["finite_gap_resolved"])
        union = {**spectrum, 'prefix_basis': 'compared_sector_union', 'sector': {
            'charge_label': None, 'physical_full_dimension': 16, 'scoped_dimension': 16,
            'unresolved_dimension': 8}}
        # Qualified low-prefix evidence need not include every high-energy state.
        self.assertTrue(spectral_hypothesis(4, union, geometry_supported=True)['finite_gap_resolved'])
        # Fixing no charges, or a constant charge, need not restrict the space.
        for label in ([], [0]):
            full = {**union, 'sector': {**union['sector'], 'charge_label': label}}
            self.assertTrue(spectral_hypothesis(4, full, geometry_supported=True)['finite_gap_resolved'])
        unqualified = {**union, 'prefixes': changed['prefixes']}
        self.assertEqual(spectral_hypothesis(4, unqualified, geometry_supported=True)['status'],
                         'ordered_spectrum_unresolved')
        restricted = {**union, 'sector': {**union['sector'], 'charge_label': [2], 'scoped_dimension': 6}}
        self.assertEqual(spectral_hypothesis(4, restricted, geometry_supported=True)['status'],
                         'global_sector_ordering_unavailable')
        repeated = {**spectrum, "prefixes": spectrum["prefixes"] * 2}
        with self.assertRaisesRegex(ValueError, "repeats"):
            spectral_hypothesis(4, repeated, geometry_supported=True)

    def test_target_size_view_recovers_unselected_prefix_and_preserves_unavailable_instance(self):
        numerical = Worker(self.root / "size-run", "numerical-study", numerical_task=self.root / "numerical-input")
        for shape in ([1, 1], [2, 1], [9, 9]):
            experiment_id = numerical.dispatch("numerical-study.create_experiment", {"shape": shape, "reason": "Small size-view control."})
            if shape != [9, 9]:
                numerical.dispatch("numerical-study.run", {"experiment_id": experiment_id["experiment_id"]})
        compared = numerical.dispatch("numerical-study.compare_sizes", {
            "experiment_ids": ["p0001", "p0002", "p0003"], "qs": [1], "reason": "Frozen q=1 comparison only."})
        numerical.dispatch("numerical-study.analyze", {"observations": "Two tiny spectra and one unavailable size.",
            "limitations": "No phase or scaling inference.", "next_questions": "Preserve unselected prefixes."})
        numerical.checkpoint()
        original = {str(p.relative_to(self.root / "size-run")): fixture_file(p).read_bytes()
                    for p in fixture_tree(self.root / "size-run") }
        worker = self.quantity_worker(numerical_run=self.root / "size-run")
        session = worker.comparison_session
        key = "inputs/" + session.index["numerical_resources"][compared["resource"]]["name"]
        result = worker.dispatch("target-comparison.compare_quantity", {
            "quantity": "closed_surface_dimension", "observation": key, "prediction": "inputs/interpretation.json"})
        record = json.loads(session.resources[result["resource"]])
        points = record["hypothesis_series"]
        self.assertEqual(record["predicted_dimension"], 4)
        self.assertEqual(record["original_size_request"]["qs"], [1])
        self.assertEqual([p["plan"] for p in points], ["p0001", "p0002", "p0003"])
        self.assertEqual([p["hypothesis_analysis"]["q"] for p in points], [4, 4, 4])
        self.assertEqual(points[0]["hypothesis_analysis"]["status"], "exterior_gap_unavailable")
        self.assertEqual(points[1]["hypothesis_analysis"]["status"], "finite_spectral_estimates_available")
        self.assertEqual(points[2]["run_status"], "not_run")
        self.assertEqual(points[2]["hypothesis_analysis"]["status"], "prefix_not_returned")
        self.assertNotEqual(points[2]["availability"], "ready")
        self.assertIsNone(record["bulk_gap"])
        self.assertEqual(result["hypothesis_series"], points)
        args = comparison_args()
        args["comparisons"][0]["evidence_resources"].append(result["resource"])
        worker.dispatch("target-comparison.assess", args)
        worker.checkpoint()
        self.assertEqual(len(handoff.reopen_comparison(self.root / "comparison")["quantity_files"]), 1)
        self.assertEqual(original, {str(p.relative_to(self.root / "size-run")): fixture_file(p).read_bytes()
                         for p in fixture_tree(self.root / "size-run") })

    def test_comparison_feedback_keeps_research_policy_outside_numerical_inputs(self):
        root = self.root / "closed"
        # The active kind determines permission even when its name was once a reference.
        setup_fixture(root, literature_access="disabled", policy_name="authoring.md")
        handoff.prepare_comparison_task(root / "comparison-input", proposal_run=root / "proposal",
            revision="r0001", category_root=self.root / "category", numerical_run=root / "numerical")
        comparison = Worker(root / "comparison", "target-comparison", comparison_task=root / "comparison-input")
        comparison.dispatch("target-comparison.assess", comparison_args())
        comparison.checkpoint()
        handoff.prepare_feedback_task(root / "feedback-input", comparison_run=root / "comparison")
        author = Worker(root / "feedback", "lattice-proposal", lattice_task=root / "feedback-input")
        self.assertEqual(author.dispatch("lattice-proposal.describe", {})["research_policy"], {"literature_access": "disabled"})
        for path in (root / "numerical/numerical/inputs").iterdir():
            self.assertNotIn(b'literature_access', fixture_file(path).read_bytes())
        self.assertEqual((fixture_file(root / "numerical/numerical/inputs/model.json")).read_bytes(),
                         (fixture_file(self.root / "numerical/numerical/inputs/model.json")).read_bytes())

    def test_policy_collision_is_refused_before_comparison_inputs_are_written(self):
        root = self.root / "collision"
        setup_fixture(root, literature_access="disabled", policy_name="handoff.json")
        with self.assertRaisesRegex(ValueError, "overwrite the research policy"):
            handoff.prepare_comparison_task(root / "comparison-input", proposal_run=root / "proposal",
                revision="r0001", category_root=self.root / "category", numerical_run=root / "numerical")
        self.assertFalse((root / "comparison-input").exists())

    def test_complete_join_comparison_and_old_candidate_response_preserve_upstream(self):
        before = self.snapshot()
        self.prepare()
        self.assertEqual((fixture_file(self.root / "comparison-input/blind-inputs-model.md")).read_bytes(),
                         (fixture_file(self.root / "numerical/numerical/inputs/model.md")).read_bytes())
        comparison = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        result = comparison.dispatch("target-comparison.assess", comparison_args())
        self.assertEqual(result["status"], "frozen")
        comparison.checkpoint()
        record = json.loads((fixture_file(self.root / "comparison/comparison/assessment.json")).read_text())
        self.assertEqual(len(record["all_numerical_runs"]), 2)
        handoff.prepare_feedback_task(self.root / "feedback-input", comparison_run=self.root / "comparison")
        author = Worker(self.root / "feedback", "lattice-proposal", lattice_task=self.root / "feedback-input")
        description = author.dispatch("lattice-proposal.describe", {})
        self.assertEqual(description["predecessor"]["revision"], "previous")
        guidance = description["decision_guidance"]
        self.assertEqual(set(guidance["required_sources"]),
                         {"inputs/blind-analysis.json", "inputs/comparison.json"})
        self.assertTrue(all(key in author.lattice_session.resources for key in guidance["required_sources"]))
        response = author.dispatch("lattice-proposal.decide", {"action": "study", "candidate": candidate_ref(author, "previous"), "sources": guidance["required_sources"],
                    "reason": "Retain both the numerical nonresult and the distinct comparison.",
                    })
        self.assertEqual(description["decision_guidance"]["candidates"][response["candidate"]["resource"]]["model_binding"], description["predecessor"]["model_binding"])
        self.assertEqual(author.ledger["lattice_proposal"]["revisions"], [])
        self.assertEqual(self.snapshot(), before)
        with self.assertRaisesRegex(WorkerRefused, "required feedback"):
            author.dispatch('lattice-proposal.decide', {'action': 'stop', 'reason': 'Incomplete citation control.', 'candidate': candidate_ref(author, 'previous'), 'sources': ['inputs/comparison.json']})

    def test_comparison_cannot_execute_or_edit_and_only_freezes_once(self):
        self.prepare()
        worker = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        for method in ("numerical-study.create_experiment", "numerical-study.run", "lattice-proposal.write", "finite-symmetry.propose"):
            with self.assertRaises(WorkerRefused): worker.dispatch(method, {})
        for name in ("../worker/ledger.json", "inputs/blind-analysis.json#/observations", "file:///unregistered"):
            with self.assertRaises(WorkerRefused): worker.dispatch("target-comparison.read", {"resource": name})
        bad = comparison_args(); bad["comparisons"][0]["evidence_resources"] = ["inputs/interpretation.json"]
        with self.assertRaises(WorkerRefused): worker.dispatch("target-comparison.assess", bad)
        bad = comparison_args(); bad["comparisons"][0]["relation"] = "phase_verified"
        with self.assertRaises(WorkerRefused): worker.dispatch("target-comparison.assess", bad)
        worker.dispatch("target-comparison.assess", comparison_args(worker))
        with self.assertRaisesRegex(WorkerRefused, "frozen"):
            worker.dispatch("target-comparison.assess", comparison_args(worker))

    def test_summary_requires_existing_axes_and_preserves_old_assessments(self):
        self.prepare()
        worker = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        for change in ("missing", "phase_verdict", "probability", "missing_axis"):
            args = comparison_args()
            if change == "missing": args.pop("summary")
            elif change == "phase_verdict": args["summary"]["assessment"]["direction"] = "ACCEPTED"
            elif change == "probability": args["summary"]["probability"] = 0.99
            else: args["summary"]["assessment"].pop("data_adequacy")
            with self.subTest(change=change), self.assertRaises(WorkerRefused):
                worker.dispatch("target-comparison.assess", args)
        # A refused call names its validation error; empty optional lists and
        # strings count as omitted, as a model filling every field sends them.
        with self.assertRaisesRegex(WorkerRefused, "summary"):
            worker.dispatch("target-comparison.assess", {k: v for k, v in comparison_args(worker).items() if k != "summary"})
        tolerant = comparison_args(worker); tolerant["registered_analyses"] = []; tolerant["tested_alternatives"] = []
        worker.dispatch("target-comparison.assess", tolerant); worker.checkpoint()
        record = handoff.reopen_comparison(self.root / "comparison")
        self.assertEqual(record["assessment"]["summary"], comparison_args()["summary"])
        # A synthetic historical record, produced before summaries existed.
        inline_fixture(self.root / 'comparison/comparison')
        old = record["assessment"]; old.pop("summary")
        path = self.root / "comparison/comparison/assessment.json"
        fixture_file(path).write_text(json_text(old))
        worker.ledger["target_comparison"]["assessment"].update(binding(fixture_file(path).read_bytes()))
        worker.checkpoint()
        original = fixture_file(path).read_bytes()
        self.assertNotIn("summary", handoff.reopen_comparison(self.root / "comparison")["assessment"])
        self.assertEqual(fixture_file(path).read_bytes(), original)

    def test_changed_numeric_model_cannot_be_joined_to_the_original_proposal(self):
        physical = handoff.reopen_proposal(self.root / "proposal", "r0001", self.root / "category")["physical"]
        physical["instance"]["shape"] = [1, 1]
        with self.assertRaisesRegex(ValueError, "different physical"):
            handoff.reopen_numerical(self.root / "numerical", physical)

    def test_missing_failed_attempt_is_not_a_complete_frozen_analysis(self):
        worker = self.numerical
        worker.ledger["numerical_study"]["runs"].pop()
        worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "every attempted"):
            self.prepare()

    def test_rebinding_cannot_hide_a_failed_attempt_directory(self):
        worker = self.numerical
        worker.ledger["numerical_study"]["runs"].pop()
        p = self.root / "numerical/numerical/analysis.json"
        analysis = json.loads(fixture_file(p).read_text()); analysis["runs"].pop()
        fixture_file(p).write_text(json_text(analysis))
        worker.ledger["numerical_study"]["analysis"].update(binding(fixture_file(p).read_bytes()))
        worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "attempt directory"):
            self.prepare()

    def test_rebound_plan_cannot_change_microscopic_terms(self):
        directory = self.root / "numerical/numerical/plans/p0001"
        p = directory / "model.json"
        model = json.loads(fixture_file(p).read_text()); model["terms"][0]["coefficient"] = 2
        fixture_file(p).write_text(json_text(model))
        request = json.loads((fixture_file(directory / "request.json")).read_text())
        request["model"].update(binding(fixture_file(p).read_bytes()))
        (fixture_file(directory / "request.json")).write_text(json_text(request))
        self.numerical.ledger["numerical_study"]["plans"][0].update(binding((fixture_file(directory / "request.json")).read_bytes()))
        self.numerical.checkpoint()
        with self.assertRaisesRegex(ValueError, "microscopic"):
            self.prepare()

    def test_changed_output_and_unfrozen_analysis_are_refused(self):
        p = self.root / "numerical/numerical/runs/p0001/spectrum.json"
        fixture_file(p).write_bytes(fixture_file(p).read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "Changed research"):
            self.prepare()
        self.numerical.ledger["numerical_study"]["analysis"] = None
        self.numerical.checkpoint()
        with self.assertRaisesRegex(ValueError, "freeze"):
            self.prepare()

    def test_checked_reader_keeps_bindings_distinct_and_does_not_survive_an_operation(self):
        from autotqft.realization.resource_read import checked_reader
        path = self.root/'owned-evidence.json'
        raw = b'{"value": 1}\n'
        fixture_file(path).write_bytes(raw)
        expected = binding(raw)
        read = checked_reader()
        self.assertEqual(read(self.root, path.name, expected), raw)
        self.assertIsNone(read(self.root, path.name, expected, check_only=True))
        with self.assertRaisesRegex(ValueError, 'Changed research'):
            read(self.root, path.name, binding(b'{"value": 2}\n'), check_only=True)
        with self.assertRaisesRegex(ValueError, 'Invalid artifact'):
            read(self.root, 'folder/../'+path.name, expected, check_only=True)
        fixture_file(path).unlink()
        with self.assertRaisesRegex(ValueError, 'Missing research'):
            read(self.root, path.name, expected, check_only=True)
        # A separate consumer must see intervening corruption, never an old cache.
        fixture_file(path).write_bytes(b'{"value": 2}\n')
        with self.assertRaisesRegex(ValueError, 'Changed research'):
            checked_reader()(self.root, path.name, expected, check_only=True)

    def test_changed_target_and_reference_escape_are_refused(self):
        with patch.object(handoff, "export_category_input", return_value={"another": "category"}):
            with self.assertRaisesRegex(ValueError, "target"):
                self.prepare()
        for path in ("../proposal-input/category.json", "/private", "inputs/../analysis.json"):
            with self.assertRaises(ValueError): handoff.read_file(self.root, path)

    def test_new_revision_retains_cross_session_predecessor(self):
        self.prepare()
        comparison = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        comparison.dispatch("target-comparison.assess", comparison_args()); comparison.checkpoint()
        handoff.prepare_feedback_task(self.root / "feedback-input", comparison_run=self.root / "comparison")
        author = Worker(self.root / "feedback", "lattice-proposal", lattice_task=self.root / "feedback-input")
        for name, resource in (("model.json", "proposal-model.json"), ("source.md", "proposal-source.md")):
            author.dispatch("lattice-proposal.write", {"name": name, "text": (fixture_file(self.root / "feedback-input" / resource)).read_text()})
        revision = author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                    "assembly_notes": ["Mechanism-note refinement control; Hamiltonian unchanged."], "predecessor": "previous",
                    "change_reason": "Record the refined scope separately without replacing the prior proposal."})
        self.assertEqual(revision["predecessor"], "previous")
        self.assertEqual(revision["predecessor_origin"], author.lattice_session.predecessor["origin"])


class EpisodeHandoffTest(unittest.TestCase):
    def test_initial_and_followup_tasks_protect_a_shared_numerical_owner(self):
        task = self.root/'numerical-input'
        initial = Worker(self.root/'episode-initial', 'numerical-study', numerical_task=task)
        self.addCleanup(initial.close)
        key = initial.dispatch('numerical-study.create_experiment', {
            'shape': [1, 1], 'reason': 'An actual finite result for follow-up isolation.'})['experiment_id']
        self.assertEqual(initial.dispatch('numerical-study.run', {'experiment_id': key})['status'], 'computed')
        initial.checkpoint()
        initial.close()
        continued = Worker(self.root/'episode-continued', 'numerical-study', numerical_task=task,
                           numerical_context=initial.run_root)
        self.addCleanup(continued.close)
        continued.dispatch('numerical-study.analyze', {'observations': 'A finite computed spectrum.',
            'limitations': 'No thermodynamic phase inference.', 'next_questions': 'Check a separate follow-up.'})
        continued.checkpoint()
        self.sources['numerical_run'] = continued.run_root
        self.compare_and_respond('continued', 'continue')
        physical = continued.numerical_session.document
        expected = handoff.reopen_numerical(continued.run_root, physical)
        options = dict(policy=continued.numerical_session.policy,
            category_run=self.sources['category_run'], validation=1,
            proposal_run=self.sources['proposal_run'], revision=self.sources['revision'],
            checks=self.sources['checks'], previous_numerical_run=continued.run_root)
        request = {'sources': self.sources, 'policy': continued.numerical_session.policy, 'max_rounds': 1}
        launch = lambda *_: self.fail('Reject the root before launching a role.')
        for parent in (initial.run_root, continued.numerical_session.root):
            bad = parent/'runs/nested-task'
            for operation in (
                lambda: legacy_study_test_support.prepare_initial_task(bad, **options),
                lambda: self.prepare(name=bad),
                lambda: legacy_study_test_support.run_loop(bad, launch=launch, **request),
                lambda: legacy_study_test_support.run_cohort(bad, requests=[request], launch=launch),
            ):
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    operation()
                self.assertFalse(bad.exists())

        # Actual completed-input routing creates a step referring to the shared
        # owner outside its own allocation. Recovery must protect that owner too.
        sources = {k: v for k, v in self.sources.items()
                   if k not in {'numerical_run', 'comparison_run', 'feedback_run'}}
        allocation = self.root/'shared-input-loop'
        result = legacy_study_test_support.run_loop(allocation, sources=sources, policy=continued.numerical_session.policy,
            initial=True, max_rounds=0, completed_numerical_run=continued.run_root,
            launch=self.loop_launcher(['stop'], [], initial=True))
        self.assertNotEqual(result['status'], 'stage_incomplete', result)
        from autotqft.realization.research_report import write_loop_report
        for parent in (initial.run_root, continued.numerical_session.root):
            bad = parent/'runs/nested-step'
            with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                research_loop.continue_completed_step(bad, step=allocation/'step-0000', launch=launch)
            self.assertFalse(bad.exists())
            report = parent/'measurements/derived-report.md'
            with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                write_loop_report(allocation, report)
            self.assertFalse(report.exists())
        write_loop_report(allocation, self.root/'safe-shared-input-report.md')
        self.assertEqual(legacy_study_test_support.prepare_initial_task(self.root/'safe-initial-task', **options)['status'],
                         'numerical_input_ready')
        self.assertEqual(self.prepare()['status'], 'numerical_input_ready')
        next_worker = self.execute()
        self.addCleanup(next_worker.close)
        handoff.reopen_numerical(next_worker.run_root, physical)
        self.assertEqual(handoff.reopen_numerical(continued.run_root, physical), expected)

    """Routing controls use a mocked category join and real tiny numerical output."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.numerical = setup_fixture(self.root)
        for target, value in (("autotqft.realization.study_handoff.export_category_input", CATEGORY),
                              ("autotqft.realization.category_handoff.select_category", (
                                  {"source_scope":"selected_category_validation",
                                   "fixture":"Transport-only category join, not fabricated category evidence."},
                                  self.root / "category-run/validations/0001"))):
            mocked = patch(target, return_value=deepcopy(value))
            reader = mocked.start(); self.addCleanup(mocked.stop)
            if target.endswith('select_category'):
                def select(*, category_run=None, validation=None, category_root=None):
                    if category_run is not None and validation != 1:
                        raise ValueError('Select a recorded category validation explicitly.')
                    return ({'source_scope':'selected_category_validation', 'fixture':'Transport-only category join.'},
                            category_root or self.root/'category-run/validations/0001')
                reader.side_effect = select
        self.check = self.check_report(self.root / "proposal", "r0001", "check.json")
        self.sources = {"category_run": self.root / "category-run", "validation": 1,
                        "proposal_run": self.root / "proposal", "revision": "r0001",
                        "numerical_run": self.root / "numerical", "checks": [self.check]}
        self.author = self.compare_and_respond("first", "continue")

    def check_report(self, run, revision, name, status="unsupported"):
        root = Path(run) / "lattice/revisions" / revision
        record = json.loads((fixture_file(root / "record.json")).read_bytes())
        report = {"subject": {k: record[k] for k in ("model_binding", "source_binding")},
                  "checker": {"name": "explicit nonresult routing control",
                              "source_binding": binding(fixture_file(Path(__file__)).read_bytes())},
                  "checks": [{"id": "source", "area": "source_fidelity", "status": status,
                              "claim": "No scientific source-conformance proof in this transport control.",
                              "scope": "Synthetic checker outcome only.", "findings": {}},
                             {"id": "mechanism", "area": "mechanism", "status": "failed",
                              "claim": "An optional mechanism may fail without excluding numerical study.",
                              "scope": "Injected routing counterexample, not a physical theorem.", "findings": {}}],
                  "phase_assessment": "not_assessed"}
        path = self.root / name
        fixture_file(path).write_text(json_text(report))
        return path

    def compare_and_respond(self, stem, decision):
        comparison_input = self.root / (stem + "-comparison-input")
        comparison_run = self.root / (stem + "-comparison")
        feedback_input = self.root / (stem + "-feedback-input")
        feedback_run = self.root / (stem + "-feedback")
        handoff.prepare_comparison_task(comparison_input, proposal_run=self.sources["proposal_run"],
            revision=self.sources["revision"], category_root=self.root / "category-run/validations/0001",
            numerical_run=self.sources["numerical_run"], reviews=self.sources["checks"])
        comparison = Worker(comparison_run, "target-comparison", comparison_task=comparison_input)
        args = comparison_args(comparison)
        args["feedback"] = "TARGET_AWARE_COMPARISON_CANARY: retain uncertainty."
        comparison.dispatch("target-comparison.assess", args); comparison.checkpoint()
        handoff.prepare_feedback_task(feedback_input, comparison_run=comparison_run)
        author = Worker(feedback_run, "lattice-proposal", lattice_task=feedback_input)
        self.respond(author, decision)
        self.sources.update(comparison_run=comparison_run, feedback_run=feedback_run)
        return author

    def respond(self, author, decision, **extra):
        successor = extra.pop('successor_revision', None)
        action = {'continue': 'study', 'revise': 'study' if successor else 'research',
                  'research': 'research', 'stop': 'stop'}[decision]
        result = author.dispatch('lattice-proposal.decide', {
            'action': action, 'candidate': candidate_ref(author, successor or 'previous'),
            **({'stop_kind': 'pause'} if decision == 'stop' else {}),
            'reason': 'TARGET_AWARE_PROPOSER_CANARY: scoped research choice, not a numerical instruction.',
            'sources': author.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources'], **extra})
        author.checkpoint()
        return result

    def prepare(self, name="next-input", **kwargs):
        return legacy_study_test_support.prepare_followup_task(self.root / name,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9},
            **self.sources, **kwargs)

    def execute(self, task="next-input", run="next", unavailable=False, derived=False):
        worker = Worker(self.root / run, "numerical-study", numerical_task=self.root / task)
        worker.dispatch("numerical-study.create_experiment", {"shape": [2, 1], "reason": "A distinct tiny physical instance."})
        if unavailable:
            with patch.object(numerical_program.dense_reference, "solve", side_effect=ReferenceUnavailable("Injected nonresult.")):
                worker.dispatch("numerical-study.run", {"experiment_id": "p0001"})
        else:
            worker.dispatch("numerical-study.run", {"experiment_id": "p0001"})
        if derived:
            worker.dispatch("numerical-study.measure", {"experiment_id": "p0001", "kind": "local", "qs": [1, 2],
                "factor_indices": [0], "pairs": [], "memory_bytes": 256*1024**2, "reason": "Selected retained-state control."})
            worker.dispatch("numerical-study.create_experiment", {"shape": [1, 1], "reason": "A separate small comparison size."})
            worker.dispatch("numerical-study.run", {"experiment_id": "p0002"})
            worker.dispatch("numerical-study.compare_sizes", {"experiment_ids": ["p0001", "p0002"], "qs": [1, 2],
                "reason": "Preserve two finite-size observations, without a scaling claim."})
        worker.dispatch("numerical-study.analyze", {"observations": "The current attempt is retained with its actual status.",
                        "limitations": "No phase or size-scaling claim.", "next_questions": "Further independent diagnostics."})
        worker.checkpoint()
        return worker

    def test_independent_observations_survive_comparison_feedback_and_continuation(self):
        self.prepare()
        worker = self.execute(derived=True)
        original = {p: raw for p, raw in worker.numerical_session.resources.items()
                    if p.startswith(("measurements/", "size-analyses/"))}
        self.assertEqual(len(original), 2)
        self.sources["numerical_run"] = worker.run_root
        self.compare_and_respond("derived", "continue")
        comparison = Worker(self.root / "reference-reader", "target-comparison",
                            comparison_task=self.root / "derived-comparison-input")
        mapping = comparison.comparison_session.index["numerical_resources"]
        measured = json.loads(original["measurements/m0001.json"])
        reference = measured["spectral_evidence_reference"]
        selected = mapping[reference["resource"]]
        chunks, offset = [], 0
        while offset is not None:
            page = comparison.dispatch("target-comparison.read", {"resource": "inputs/" + selected["name"], "offset": offset})
            self.assertEqual({key: page[key] for key in ("sha256", "byte_count")},
                             {key: reference[key] for key in ("sha256", "byte_count")})
            chunks.append(page["text"])
            offset = page["next_offset"]
        self.assertEqual("".join(chunks).encode(), worker.numerical_session.resources[reference["resource"]])
        handoff.inspect_episode(**self.sources)
        self.prepare("derived-next-input")
        later = Worker(self.root / "derived-next", "numerical-study", numerical_task=self.root / "derived-next-input")
        for path, raw in original.items():
            self.assertEqual(later.numerical_session.resources["history/s0002/" + path], raw)
        self.assertNotIn(b"TARGET_AWARE_COMPARISON_CANARY", b"\n".join(later.numerical_session.resources.values()))

    def test_actual_followup_uses_complete_blind_history_without_target_feedback(self):
        episode = handoff.inspect_episode(**self.sources)
        self.assertEqual(episode["decision"], "study")
        route = self.prepare()
        self.assertTrue(route["task_created"])
        self.assertEqual(route["history_studies"], 1)
        worker = self.execute()
        history = worker.dispatch("numerical-study.describe", {})["history"]
        self.assertEqual(history[0]["attempts"], [{"experiment_id": "p0001", "status": "computed"},
                                                 {"experiment_id": "p0002", "status": "unavailable"}])
        self.assertEqual(worker.numerical_session.resources[history[0]["analysis_resource"]],
                         self.numerical.numerical_session.resources["analysis.json"])
        exposed = b"\n".join(worker.numerical_session.resources.values())
        self.assertNotIn(b"TARGET_AWARE_", exposed)
        self.assertNotIn(b"Fixture density Hamiltonian", exposed)
        for name in ("inputs/comparison.json", "inputs/category.json", "inputs/predecessor.json"):
            with self.assertRaises(WorkerRefused):
                worker.dispatch("numerical-study.read", {"resource": name})
        done = handoff.reopen_followup(route, self.root / "next")
        self.assertEqual(done["status"], "followup_study_frozen")
        self.assertEqual(done["attempts"], [{"plan": "p0001", "status": "computed"}])
        self.assertEqual(self.author.ledger["lattice_proposal"]["revisions"], [])

    def test_target_packets_are_refused_without_a_research_override(self):
        packet = {'question': 'Use a supplied manifold hypothesis.', 'target_answers': 'supplied',
                  'resources': {'hypothesis.json': {'kind': 'reference', 'text': '{"q": 2}'}}}
        with self.assertRaisesRegex(ValueError, 'New numerical research'):
            self.prepare('rejected-packet', research=packet)
        self.assertFalse((self.root/'rejected-packet').exists())
        with self.assertRaises(TypeError):
            self.prepare('removed-override', target_blind=False)
        self.assertFalse((self.root/'removed-override').exists())
        packet['target_answers'] = 'not_supplied'
        for kind in ('category', 'physical_interpretation', 'target_aware_analysis'):
            packet['resources']['hypothesis.json']['kind'] = kind
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'independent comparison'):
                self.prepare('rejected-kind', research=packet)
        self.assertFalse((self.root/'rejected-kind').exists())

    def test_lattice_selected_question_reaches_numerics_without_feedback_context(self):
        packet = {"question": "Which coupling regimes have a stable exterior gap and weak local distinguishability?",
                  "target_answers": "not_supplied", "resources": {}}
        self.respond(self.author, "continue", numerical_research=packet)
        route = self.prepare()
        worker = self.execute()
        context = worker.dispatch("numerical-study.describe", {})
        self.assertEqual(context["research_question"], packet["question"])
        self.assertEqual(context["research"]["current"]["selection_context"], "target_aware_lattice_proposer")
        self.assertEqual(handoff.reopen_followup(route, worker.run_root)["status"], "followup_study_frozen")
        for key, raw in worker.numerical_session.resources.items():
            self.assertNotIn(b"TARGET_AWARE_", raw, key)
        with self.assertRaisesRegex(ValueError, "questions differ"):
            self.prepare("conflicting", research={**packet, "question": "A conflicting external question."})
        with self.assertRaises(WorkerRefused):
            self.respond(self.author, "continue", numerical_research={**packet, "target_answers": "supplied"})
        calls = []
        result = legacy_study_test_support.run_loop(self.root / "question-loop", sources=self.sources,
            policy=worker.numerical_session.policy, max_rounds=1,
            launch=self.loop_launcher(["stop"], calls,
                research={**packet, "selection_context": "target_aware_lattice_proposer"}))
        self.assertEqual(result["status"], "stopped_by_proposer", result)
        observed = json.loads((fixture_file(self.root / "question-loop/step-0001/numerical-input/research.json")).read_bytes())
        self.assertEqual(observed["question"], packet["question"])
        self.assertEqual(observed["selection_context"], "target_aware_lattice_proposer")
        self.assertEqual(handoff.inspect_episode(**result["latest_episode_sources"])["decision"], "stop")

    def test_general_research_survives_restricted_continuation_without_target_import(self):
        packet = {'question': 'Assess finite spectral reliability and useful follow-up questions.',
                  'target_answers': 'not_supplied',
                  'resources': {'method.md': {'kind': 'reference',
                    'text': 'Inspect internal splitting and exterior gaps without assuming a manifold.'}}}
        self.prepare(research=packet)
        worker = self.execute()
        self.sources['numerical_run'] = worker.run_root
        self.compare_and_respond('general', 'continue')
        self.prepare('general-next')
        later = self.execute(task='general-next', run='general-later')
        exposure = later.dispatch('numerical-study.describe', {})['research']
        self.assertIsNone(exposure['current'])
        self.assertEqual(exposure['history'][-1]['target_answers'], 'not_supplied')
        for key, raw in later.numerical_session.resources.items():
            self.assertNotIn(b'TARGET_AWARE_', raw, key)
        from autotqft.realization.research_report import numerical_report
        report = numerical_report(later.run_root, base=self.root)
        self.assertIn('not\\_supplied', report)
        self.assertNotIn('explicit hypotheses supplied', report)

    def test_unknown_packets_are_refused_but_historical_format_remains_readable(self):
        for packet in ({'question': 'Legacy unclassified context.', 'resources': {}},
                       {'question': 'Invalid declaration.', 'resources': {}, 'target_answers': 'unknown'}):
            with self.subTest(packet=packet), self.assertRaises(ValueError):
                self.prepare('refused-context', research=packet)
        self.assertFalse((self.root/'refused-context').exists())
        numerical_program.validate_research({'question': 'Legacy unclassified context.', 'resources': {}})

    def test_default_numerical_inputs_do_not_depend_on_undisclosed_target(self):
        inputs = []
        for ordinal in (1, 2):
            root = self.root/('target-%s' % ordinal)
            target = {**CATEGORY, 'fixture': 'HIDDEN_TARGET_%s' % ordinal}
            with patch(__name__+'.CATEGORY', target), patch.object(handoff, 'export_category_input', return_value=target):
                setup_fixture(root)
                check = self.check_report(root/'proposal', 'r0001', 'target-check-%s.json' % ordinal)
                route = legacy_study_test_support.prepare_initial_task(root/'prepared',
                    policy={'max_dimension': 256, 'max_cells': 8, 'max_runs': 2, 'quality_tolerance': 1e-9},
                    category_run=self.sources['category_run'], validation=1,
                    proposal_run=root/'proposal', revision='r0001', checks=[check],
                    previous_numerical_run=self.sources['numerical_run'])
                inputs.append({p.name: fixture_file(p).read_bytes() for p in (root/'prepared').iterdir() if p.is_file()})
                self.assertIsNone(route['research_context']['current'])
                worker = Worker(root/'probe', 'numerical-study', numerical_task=root/'prepared')
                for raw in worker.numerical_session.resources.values():
                    self.assertNotIn(b'HIDDEN_TARGET', raw)
                for name in ('inputs/category.json', 'inputs/comparison.json', 'inputs/research.json'):
                    with self.assertRaises(WorkerRefused):
                        worker.dispatch('numerical-study.read', {'resource': name})
        self.assertEqual(inputs[0], inputs[1])

    def test_loop_carries_selected_packet_once_and_preserves_its_history(self):
        packet = {'question': 'Assess finite evidence and useful next questions.',
                  'target_answers': 'not_supplied', 'resources': {'method.json': {
                    'kind': 'reference', 'text': '{"scope": "Convergence does not establish lowest-index coverage."}'}}}
        calls = []
        root = self.root/'selected-loop'
        result = legacy_study_test_support.run_loop(root, sources=self.sources,
            policy={'max_dimension': 256, 'max_cells': 8, 'max_runs': 1, 'quality_tolerance': 1e-9},
            max_rounds=2, numerical_research=packet,
            launch=self.loop_launcher(['continue', 'stop'], calls, research=packet))
        self.assertEqual(result['status'], 'stopped_by_proposer', result)
        self.assertEqual(json.loads((fixture_file(root/'step-0001/numerical-input/research.json')).read_bytes()), packet)
        self.assertFalse((root/'step-0002/numerical-input/research.json').exists())
        history = json.loads((fixture_file(root/'step-0002/numerical-input/history.json')).read_bytes())
        self.assertEqual(json.loads(history['studies'][-1]['files']['inputs/research.json']), packet)
        self.assertEqual(result['candidate_summary']['summary']['assessment']['data_adequacy'], 'INSUFFICIENT_DATA')

    def test_candidate_summary_is_independent_of_research_stop(self):
        original = handoff.inspect_episode(**self.sources)["candidate_summary"]
        self.assertEqual(original["summary"], comparison_args()["summary"])
        args = {"candidate": candidate_ref(self.author, "previous"), "action": "stop", "reason": "Allocation exhausted, no physical rejection.",
                "sources": ["inputs/blind-analysis.json", "inputs/comparison.json"]}
        with self.assertRaisesRegex(WorkerRefused, "Specify pause"):
            self.author.dispatch("lattice-proposal.decide", args)
        for kind in ("pause", "abandon_candidate", "complete_episode"):
            self.author.dispatch("lattice-proposal.decide", {**args, "stop_kind": kind}); self.author.checkpoint()
            episode = handoff.inspect_episode(**self.sources)
            self.assertEqual(episode["candidate_summary"], original)
            self.assertEqual(episode["feedback"]["decision"]["stop_kind"], kind)
        # A stop qualifier on a non-stop decision is ignored and recorded, not refused.
        tolerated = self.author.dispatch("lattice-proposal.decide", {**args, "action": "study", "stop_kind": "pause"})
        self.assertEqual((tolerated["action"], tolerated["ignored_inputs"]), ("study", ["stop_kind"]))
        self.assertNotIn("stop_kind", tolerated)

    def test_independent_candidate_reaches_the_whole_loop_without_its_producer(self):
        import shutil
        run = self.root/'proposal'
        selected = handoff.reopen_proposal(run, 'r0001', self.root/'category')
        shutil.rmtree(run/'worker')
        (fixture_file(run/'lattice/inputs/inputs.json')).unlink()
        calls = []
        result = legacy_study_test_support.run_loop(self.root/'independent-candidate',
            sources={'category_root':self.root/'category', 'proposal_run':run, 'revision':'r0001',
                     'candidate_reference':selected['reference'], 'checks':[self.check]},
            policy={'max_dimension':256, 'max_cells':8, 'max_runs':1, 'quality_tolerance':1e-9},
            initial=True, max_rounds=0, launch=self.loop_launcher(['stop'], calls, initial=True))
        self.assertEqual(result['status'], 'stopped_by_proposer', result)
        self.assertEqual(calls, ['numerical-study','target-comparison','lattice-proposal'])
        handoff.inspect_episode(**result['latest_episode_sources'])
        selection = json.loads((fixture_file(self.root/'independent-candidate/step-0000/selection.json')).read_bytes())
        self.assertIsNone(selection['research_origin'])
        self.assertEqual(selection['sources']['candidate_reference'], selected['reference'])
        self.assertFalse((run/'worker').exists())

    def loop_launcher(self, decisions, calls, *, failure=None, execution=None, initial=False, research=None):
        decisions = iter(decisions)

        def launch(program, task, run):
            calls.append(program)
            if failure == program: return 17
            key = {"numerical-study": "numerical_task", "target-comparison": "comparison_task",
                   "lattice-proposal": "lattice_task"}[program]
            options = {key: task}
            if execution is not None and program == "numerical-study":
                options["numerical_execution"] = execution[str(run)]
            worker = Worker(run, program, **options)
            if program == "numerical-study":
                exposed = b"\n".join(worker.numerical_session.resources.values())
                if research is not None and calls.count("numerical-study") == 1:
                    self.assertEqual(json.loads(worker.numerical_session.resources["inputs/research.json"]), research)
                else:
                    self.assertNotIn("inputs/research.json", worker.numerical_session.resources)
                self.assertNotIn(b"TARGET_AWARE_", worker.numerical_session.resources["inputs/model.json"])
                worker.dispatch("numerical-study.create_experiment", {"shape": [1, 1], "reason": "Tiny driver connection control."})
                worker.dispatch("numerical-study.run", {"experiment_id": "p0001"})
                worker.dispatch("numerical-study.analyze", {"observations": "A finite spectrum.",
                    "limitations": "No thermodynamic inference.", "next_questions": "Independent future measurements."})
            elif program == "target-comparison":
                worker.dispatch("target-comparison.assess", comparison_args(worker))
            else:
                exposed = b"\n".join(worker.lattice_session.resources.values())
                if not initial or calls.count("lattice-proposal") > 1:
                    self.assertIn(b"TARGET_AWARE_PROPOSER_CANARY", exposed)
                worker.dispatch("lattice-proposal.write", {"name": "continuation.md", "freeze": True,
                    "text": "PRIOR_LATTICE_RESEARCH_CANARY: unresolved mechanism; preserve across rounds."})
                self.respond(worker, next(decisions))
            worker.checkpoint()
            return 0
        return launch

    def run_loop(self, name, decisions=(), *, rounds=2, failure=None, **kwargs):
        calls = []
        result = legacy_study_test_support.run_loop(self.root / name, sources=self.sources,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9},
            max_rounds=rounds, launch=self.loop_launcher(decisions, calls, failure=failure), **kwargs)
        return result, calls

    def automatic_launcher(self, calls, *, choose=True, numerical_decisions=("stop",), change=True, before=None):
        decisions = iter(numerical_decisions)

        def submit(worker, coefficient, previous=None):
            model = json.loads((fixture_file(self.root / "proposal/lattice/revisions/r0001/model.json")).read_bytes())
            model["terms"][-1]["coefficient"] = coefficient
            worker.dispatch("lattice-proposal.write", {"name": "model.json", "text": json_text(model)})
            worker.dispatch("lattice-proposal.write", {"name": "source.md", "text": "TARGET_AWARE_SOURCE_CANARY: synthetic density formula."})
            return worker.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                "assembly_notes": ["Selection and lineage control; no phase claim."],
                **({"predecessor": "previous", "change_reason": "A selected physical change."} if previous else {})})

        def launch(program, task, run):
            calls.append((program, str(task), str(run)))
            key = {"lattice-proposal": "lattice_task", "proposal-check": "check_task",
                   "numerical-study": "numerical_task", "target-comparison": "comparison_task"}[program]
            worker = Worker(run, program, **{key: task})
            if before is not None and before(program, worker):
                pass
            elif program == "proposal-check":
                self.assertNotIn("category.json", [p.name for p in task.iterdir()])
                report = {"checks": [{"id": "finite", "role": "subject_claim", "area": "source_fidelity", "status": "unsupported",
                    "claim": "TARGET_AWARE_CHECK_CANARY: no source proof in this transport control.",
                    "scope": "Synthetic nonresult.", "findings": {}}], "phase_assessment": "not_assessed"}
                worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": "# Explicit nonresult control"})
                worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text(report)})
                worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt",
                    "evidence": ["inputs/model.json"]})
            elif program == "numerical-study":
                exposed = b"\n".join(worker.numerical_session.resources.values())
                self.assertNotIn(b"TARGET_AWARE_SOURCE_CANARY", exposed)
                self.assertNotIn(b"conditional target data", exposed)
                self.assertNotIn(b"TARGET_AWARE_", worker.numerical_session.resources["inputs/model.json"])
                worker.dispatch("numerical-study.create_experiment", {"shape": [1, 1], "reason": "Tiny independent numerical routing control."})
                worker.dispatch("numerical-study.run", {"experiment_id": "p0001"})
                worker.dispatch("numerical-study.analyze", {"observations": "A complete finite spectrum.",
                    "limitations": "No physical phase inference.", "next_questions": "Further blind measurements."})
            elif program == "target-comparison":
                worker.dispatch("target-comparison.assess", comparison_args(worker))
            else:
                previous = worker.dispatch("lattice-proposal.describe", {})["predecessor"]
                if previous is None:
                    submit(worker, 3)
                    submit(worker, 7)  # Retain this later submission without selecting it.
                    if choose:
                        worker.dispatch('lattice-proposal.decide', {'action': 'study', 'reason': 'Explicitly select the first candidate; the later submission remains unselected.', 'candidate': candidate_ref(worker, 'r0001'), 'sources': ['revisions/r0001/record.json', *worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources']]})
                else:
                    decision = "continue" if previous["feedback_stage"] == "proposal_checks" else next(decisions)
                    args = {"revision": "previous", "decision": decision,
                            "reason": "TARGET_AWARE_RESPONSE_CANARY: research decision only.",
                            "feedback_resources": previous["required_feedback"]}
                    if decision == "revise":
                        successor = submit(worker, 5 if change else 3, previous)
                        args["successor_revision"] = successor["revision"]
                    elif decision == "stop":
                        args["stop_kind"] = "pause"
                    worker.dispatch('lattice-proposal.decide', {
                        'action': {'continue': 'study', 'revise': 'study', 'stop': 'stop', 'research': 'research'}[args['decision']],
                        'candidate': candidate_ref(worker, args.get('successor_revision', args['revision'])),
                        'sources': list(dict.fromkeys(args['feedback_resources'] + worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources'])), 'reason': args['reason'],
                        **{key: args[key] for key in ('stop_kind', 'numerical_research') if key in args}})
            worker.checkpoint()
            return 0
        return launch

    def prepare_generation(self, output, *, category_root, brief, **options):
        # The production category writer is separately exercised with retained
        # exact evidence. These are explicit transport-only category fixtures.
        manifest, inputs, _ = read_task(self.root / "proposal-input")
        files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
        files["brief.md"] = ("brief", fixture_file(Path(brief)).read_bytes())
        return freeze_task(output, role="lattice_proposer", files=files)

    def test_named_material_check_reaches_study_without_rechecking_on_continuation(self):
        from autotqft.realization import proposal_check_program
        from autotqft.lattice import materials
        for status in ('passed', 'failed'):
            with self.subTest(status=status):
                author = Worker(self.root / ('named-author-' + status), 'lattice-proposal',
                                lattice_task=self.root / 'proposal-input')
                self.addCleanup(author.close)
                model = fixture_file(self.root / 'proposal/lattice/revisions/r0001/model.json').read_text()
                author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': model})
                author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'A finite physical source.'})
                revision = author.dispatch('lattice-proposal.propose', {'model': 'model.json',
                    'source': 'source.md', 'assembly_notes': ['Explicit routing control.']})
                author.dispatch('lattice-proposal.decide', {'action': 'check',
                    'candidate': candidate_ref(author, revision['revision']),
                    'sources': [candidate_ref(author, revision['revision'])],
                    'reason': 'Check the exact physical definition before studying it.',
                    'checks': [{'subjects': {
                        'physical_H': 'revisions/r0001/model.json',
                        'physical_formula': 'revisions/r0001/source.md',
                        'complete_record': 'revisions/r0001/record.json'},
                        'question': 'Check the formula and its representation.', 'resources': []}]})
                author.checkpoint()
                calls = []

                def launch(program, task, run):
                    calls.append(program)
                    key = 'check_task' if program == 'proposal-check' else 'lattice_task'
                    worker = Worker(run, program, **{key: task})
                    self.addCleanup(worker.close)
                    if program == 'proposal-check':
                        report = {'phase_assessment': 'not_assessed', 'checks': [{
                            'id': 'source', 'role': 'subject_claim', 'area': 'source_fidelity',
                            'status': status, 'claim': 'The representation matches its physical source.',
                            'scope': 'Synthetic routing control, not physical qualification.', 'findings': {}}]}
                        worker.dispatch('proposal-check.write', {'name': 'checker.txt', 'text': '# Routing control'})
                        worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json_text(report)})
                        worker.dispatch('proposal-check.report', {'report': 'report.json',
                            'checker': 'drafts/checker.txt', 'evidence': ['inputs/subject.json']})
                    else:
                        guidance = worker.dispatch('lattice-proposal.describe', {})['decision_guidance']
                        worker.dispatch('lattice-proposal.decide', {'action': 'study',
                            'candidate': candidate_ref(worker, 'previous'),
                            'sources': guidance['required_sources'],
                            'reason': 'Select the unchanged candidate with the original scoped feedback.'})
                    worker.checkpoint()
                    return 0

                result = research_loop.run_lattice_research(self.root / ('named-route-' + status),
                    research_run=author.run_root, category_root=self.root / 'category',
                    max_rounds=1, max_check_rounds=0, launch=launch)
                expected = 'candidate_ready' if status == 'passed' else 'definition_or_source_repair_required'
                self.assertEqual(result['status'], expected, result)
                self.assertEqual(calls, ['proposal-check', 'lattice-proposal'])
                self.assertEqual(len(result['candidate']['checks']), 1)
                path = Path(result['candidate']['checks'][0])
                original = materials.read(path.parent, path.name)
                report = json.loads(original)
                self.assertEqual(set(report['subject']), {'physical_H', 'physical_formula', 'complete_record'})

                # The new invocation discovers original evidence from its bound
                # inputs. It neither requires remembered in-process state nor
                # reopens the original checker as an executable producer.
                candidate = {**result['candidate'], 'checks': []}
                with patch.object(proposal_check_program, 'reopen_check_run',
                                  side_effect=AssertionError('Do not recover the producer.')):
                    resumed = research_loop.run_lattice_research(self.root / ('named-cold-' + status),
                        research_run=result['research_run'], candidate=candidate,
                        category_root=self.root / 'category', max_rounds=0, max_check_rounds=0,
                        launch=lambda *_: self.fail('Do not repeat completed checking.'))
                self.assertEqual(resumed['status'], expected, resumed)
                self.assertEqual(materials.read(path.parent, path.name), original)

    def test_candidate_check_preserves_named_scope_and_rejects_changed_inputs(self):
        from autotqft.realization.lattice_task import read_proposal_check
        original = json.loads(fixture_file(self.check).read_bytes())
        subject = deepcopy(original['subject'])
        renamed = deepcopy(original)
        renamed['subject'] = {'formula': subject['source_binding'], 'Hamiltonian': subject['model_binding'],
                              'conditions': binding(b'{"charges": []}')}
        self.assertEqual(read_proposal_check(json_text(renamed).encode(), subject), renamed)
        for key in ('model_binding', 'source_binding'):
            changed = {**subject, key: binding(b'a different scientific input')}
            with self.subTest(key=key), self.assertRaises(ValueError):
                read_proposal_check(json_text(renamed).encode(), changed)
        with self.assertRaises(ValueError):
            read_proposal_check(b'[]', subject)

    def test_authored_report_cannot_replace_independently_supplied_check(self):
        author = Worker(self.root / 'authored-report', 'lattice-proposal',
                        lattice_task=self.root / 'proposal-input')
        self.addCleanup(author.close)
        for name in ('model.json', 'source.md'):
            author.dispatch('lattice-proposal.write', {'name': name, 'text': fixture_file(
                self.root / 'proposal/lattice/revisions/r0001' / name).read_text()})
        author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
            'assembly_notes': ['Check-source routing control.']})
        report = self.check_report(author.run_root, 'r0001', 'authored-check.json', status='passed')
        author.dispatch('lattice-proposal.write', {'name': 'report.md', 'text': report.read_text()})
        authored = author.dispatch('lattice-proposal.principle', {
            'title': 'Authored report lookalike', 'note': 'report.md', 'decision': 'propose',
            'claims': [{'id': 'routing', 'statement': 'Synthetic ownership control.',
                        'assumptions': [], 'scope': 'No scientific claim.'}],
            'reason': 'Retain authored text without granting independent-check authority.',
            'sources': ['revisions/r0001/record.json'], 'feedback': []})
        author.dispatch('lattice-proposal.decide', {'action': 'study',
            'candidate': candidate_ref(author, 'r0001'),
            'sources': ['revisions/r0001/record.json', authored['files'][0]['resource']],
            'reason': 'A cited authored report is not an independently supplied check.'})
        author.checkpoint()
        result = research_loop.run_lattice_research(self.root / 'authored-route',
            research_run=author.run_root, category_root=self.root / 'category',
            max_rounds=0, max_check_rounds=0,
            launch=lambda *_: self.fail('This control permits no new check.'))
        self.assertEqual(result['status'], 'check_round_limit_reached', result)
        self.assertEqual(result['candidate']['checks'], [])

    def test_automatic_generation_checks_and_numerical_revision_form_one_chain(self):
        for change in (True, False):
            with self.subTest(change=change):
                calls = []
                root = self.root / ("generated-change" if change else "generated-same")
                with patch.object(legacy_study_test_support, "prepare_lattice_task", side_effect=self.prepare_generation):
                    result = legacy_study_test_support.run_loop(root, sources={"category_run": self.sources["category_run"], "validation": 1},
                        policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
                        initial=True, proposal_brief="Explicit category-to-candidate interface control.",
                        max_check_rounds=2, max_rounds=1,
                        launch=self.automatic_launcher(calls, numerical_decisions=("revise", "stop"), change=change))
                self.assertEqual(result["status"], "stopped_by_proposer", result)
                self.assertEqual(result["additional_rounds_completed"], 1)
                self.assertEqual([c[0] for c in calls], ["lattice-proposal", "proposal-check", "lattice-proposal",
                    "numerical-study", "target-comparison", "lattice-proposal", "proposal-check", "lattice-proposal",
                    "numerical-study", "target-comparison", "lattice-proposal"])
                generated = handoff.reopen_lattice_run(root / "proposal-run")
                self.assertEqual(len(generated["revisions"]), 2)
                round0 = json.loads((fixture_file(root / "round-0000.json")).read_bytes())
                round1 = json.loads((fixture_file(root / "round-0001.json")).read_bytes())
                self.assertEqual(round0["sources"]["revision"], "r0001")
                self.assertEqual(round1["sources"]["proposal_run"], round0["sources"]["feedback_run"])
                self.assertEqual(handoff.inspect_episode(**round1["sources"])["candidate_summary"], result["candidate_summary"])
                route = json.loads((fixture_file(root / "step-0001/route.json")).read_bytes())
                self.assertEqual(route["history_studies"], 0 if change else 1)
                self.assertEqual(result["candidate_summary"]["summary"]["assessment"]["data_adequacy"], "INSUFFICIENT_DATA")

    def test_selected_numerical_question_survives_checks_only_for_its_candidate(self):
        old = {"question": "Investigate the original density interaction.",
               "target_answers": "not_supplied", "resources": {}}
        new = {**old, "question": "Investigate the revised physical hypothesis."}
        for change, update, after_numerics in (
                (None, False, False), (None, True, False),
                ("model", False, False), ("model", True, False),
                ("source", False, False), ("source", True, False),
                ("model", True, True)):
            with self.subTest(change=change, update=update, after_numerics=after_numerics):
                calls, seen = [], []
                revised = False

                def before(program, worker):
                    nonlocal revised
                    if program == "numerical-study":
                        raw = worker.numerical_session.resources.get("inputs/research.json")
                        seen.append(json.loads(raw) if raw is not None else None)
                        return False
                    if program != "lattice-proposal":
                        return False
                    previous = worker.lattice_session.predecessor
                    if previous:
                        selected_stage = "numerical_comparison" if after_numerics else "proposal_checks"
                        if previous["feedback_stage"] != selected_stage or revised:
                            return False
                        revised = True
                        if change is None:
                            self.respond(worker, "continue", **({"numerical_research": new} if update else {}))
                            return True
                    model = json.loads((fixture_file(self.root / "proposal/lattice/revisions/r0001/model.json")).read_bytes())
                    model["terms"][-1]["coefficient"] = 5 if previous and change == "model" else 3
                    worker.dispatch("lattice-proposal.write", {"name": "model.json", "text": json_text(model)})
                    worker.dispatch("lattice-proposal.write", {"name": "source.md", "text":
                        "Changed physical premise." if previous and change == "source" else "Density interaction control."})
                    record = worker.dispatch("lattice-proposal.propose", {
                        "model": "model.json", "source": "source.md", "assembly_notes": ["Question transfer control."],
                        **({"predecessor": "previous", "change_reason": "Revise the physical hypothesis."} if previous else {})})
                    args = {"revision": "previous" if previous else record["revision"],
                            "decision": "revise" if previous else "continue", "reason": "Select this physical inquiry.",
                            "feedback_resources": previous["required_feedback"] if previous else
                                ["revisions/" + record["revision"] + "/record.json"]}
                    if previous:
                        args["successor_revision"] = record["revision"]
                    if not previous or update:
                        args["numerical_research"] = new if previous else old
                    worker.dispatch('lattice-proposal.decide', {
                        'action': {'continue': 'study', 'revise': 'study', 'stop': 'stop', 'research': 'research'}[args['decision']],
                        'candidate': candidate_ref(worker, args.get('successor_revision', args['revision'])),
                        'sources': list(dict.fromkeys(args['feedback_resources'] + worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources'])), 'reason': args['reason'],
                        **{key: args[key] for key in ('stop_kind', 'numerical_research') if key in args}})
                    return True

                root = self.root / ("selected-question-%s-%s-%s" % (change, update, after_numerics))
                with patch.object(legacy_study_test_support, "prepare_lattice_task", side_effect=self.prepare_generation):
                    result = legacy_study_test_support.run_loop(root,
                        sources={"category_run": self.sources["category_run"], "validation": 1},
                        policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
                        initial=True, proposal_brief="Candidate-bound question transfer, not a phase test.",
                        max_check_rounds=2, max_rounds=int(after_numerics),
                        launch=self.automatic_launcher(calls, before=before))
                self.assertEqual(result["status"], "stopped_by_proposer", result)
                expected = new if update else old if change is None else None
                expected = [old, expected] if after_numerics else [expected]
                self.assertEqual(seen, [None if packet is None else
                    {**packet, "selection_context": "target_aware_lattice_proposer"} for packet in expected])
                self.assertEqual(handoff.inspect_episode(**result["latest_episode_sources"])["decision"], "stop")

    def test_prepared_retained_target_reaches_revisions_and_default_restricted_studies(self):
        # Actual small numerical calculations, with an explicitly mocked
        # category transport join. Real retained evidence has separate controls.
        root, calls = self.root / "retained-loop", []
        category_root = self.root / "retained-category"
        category_root.mkdir()
        selection = {"source_scope": "explicit_retained_category", "fixture": "transport only"}
        task = self.root / "proposal-input"
        original = read_task(task)
        with patch.object(research_loop.category_handoff, "select_category", return_value=(selection, category_root)), \
                patch.object(legacy_study_test_support, "export_category_input", return_value=CATEGORY):
            result = legacy_study_test_support.run_loop(root, sources={"category_root": category_root},
                policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
                initial=True, proposal_task=task, max_check_rounds=2, max_rounds=1,
                launch=self.automatic_launcher(calls, numerical_decisions=("revise", "stop")))
            self.assertEqual(result["status"], "stopped_by_proposer", result)
            self.assertEqual(result["additional_rounds_completed"], 1)
            last = json.loads((fixture_file(root / "round-0001.json")).read_bytes())
            self.assertNotIn("category_run", last["sources"])
            self.assertNotIn("validation", last["sources"])
            episode = handoff.inspect_episode(**last["sources"])
            self.assertIsNone(episode["selected_validation"])
            self.assertEqual(episode["category"], selection)
            self.assertEqual(episode["candidate_summary"], result["candidate_summary"])
            self.assertEqual(legacy_study_test_support.prepare_followup_task(self.root / "retained-stop", policy={},
                **last["sources"])["status"], "stopped_by_proposer")
        self.assertEqual(read_task(task), original)
        self.assertEqual([c[0] for c in calls].count("numerical-study"), 2)
        self.assertEqual([c[0] for c in calls].count("proposal-check"), 2)

    def test_automatic_generation_requires_explicit_selection_and_retains_all_submissions(self):
        calls = []
        with patch.object(legacy_study_test_support, "prepare_lattice_task", side_effect=self.prepare_generation):
            result = legacy_study_test_support.run_loop(self.root / "unselected-generation",
                sources={"category_run": self.sources["category_run"], "validation": 1}, policy={},
                initial=True, proposal_brief="Transport control.", max_check_rounds=1, max_rounds=0,
                launch=self.automatic_launcher(calls, choose=False))
        self.assertEqual(result["status"], "candidate_selection_required", result)
        self.assertEqual([c[0] for c in calls], ["lattice-proposal"])
        self.assertIsNone(result["candidate_summary"])
        self.assertFalse((self.root / "unselected-generation/round-0000.json").exists())
        record = json.loads((fixture_file(self.root / "unselected-generation/proposal-result.json")).read_bytes())
        self.assertEqual(len(record["revisions"]), 2)

    def test_research_question_feedback_then_candidate_uses_the_existing_blind_chain(self):
        calls, subjects = [], []

        def before(program, worker):
            if program == "proposal-check" and set(worker.check_session.subject) == {"principle_binding"}:
                subjects.append(worker.check_session.subject)
                worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": "# Explicit transport-only nonresult\n"})
                worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text({
                    "phase_assessment": "not_assessed", "checks": [{"id": "question", "role": "subject_claim", "area": "mechanism",
                    "status": "unsupported", "claim": "TARGET_AWARE_RESEARCH_CANARY", "scope": "No phase evidence",
                    "findings": "The synthetic optional question remains unresolved."}]})})
                worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt", "evidence": ["inputs/" + json.loads(worker.check_session.resources["inputs/subject.json"])["principle_binding"]["name"]]})
                return True
            if program != "lattice-proposal" or worker.lattice_session.predecessor:
                return False
            session = worker.lattice_session
            if "inputs/research-feedback.json" not in session.resources:
                worker.dispatch('lattice-proposal.decide', {'action': 'research', 'reason': 'TARGET_AWARE_RESEARCH_CANARY: agent-selected further inquiry without a model or principle.', 'sources': ['inputs/brief.md']})
                return True
            guide = read_feedback(worker)
            worker.dispatch("lattice-proposal.write", {"name": "principle.md", "text": "TARGET_AWARE_RESEARCH_CANARY: no physical theorem."})
            args = {"title": "A conditional construction question", "note": "principle.md",
                "claims": [{"id": "question", "statement": "Synthetic claim", "assumptions": [], "scope": "Transport only"}],
                "decision": "propose", "reason": "An optional mechanism question before selecting a model.", "sources": [], "feedback": []}
            if not guide["reports"]:
                self.assertIsNotNone(guide["decision"])
                principle = worker.dispatch("lattice-proposal.principle", args)
                worker.dispatch('lattice-proposal.decide', {'action': 'check', 'reason': 'Check the explicit finite proposition.',
                    'sources': ['inputs/brief.md'], 'checks': [{'subjects': {'principle_binding': principle['resource']}, 'question': 'Check the explicit finite proposition.', 'resources': []}]})
                return True
            for ref in guide['reports']:
                report = json.loads(session.resources[ref['resource']])
                self.assertEqual(report['checks'][0]['status'], 'unsupported')
                self.assertEqual(report['phase_assessment'], 'not_assessed')
            return False  # The existing fixture now submits and selects a candidate.

        root = self.root / "construction-to-study"
        with patch.object(legacy_study_test_support, "prepare_lattice_task", side_effect=self.prepare_generation):
            result = legacy_study_test_support.run_loop(root,
                sources={"category_run": self.sources["category_run"], "validation": 1},
                policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
                initial=True, proposal_brief="Research feedback and subsequent physical-only execution control.",
                max_research_rounds=2, max_check_rounds=1, max_rounds=0,
                launch=self.automatic_launcher(calls, before=before))
        self.assertEqual(result["status"], "stopped_by_proposer", result)
        self.assertEqual(len(subjects), 1)
        self.assertTrue(result["initial_study_completed"])
        self.assertEqual([p for p, _, _ in calls], ["lattice-proposal", "lattice-proposal", "proposal-check", "lattice-proposal",
            "proposal-check", "lattice-proposal", "numerical-study", "target-comparison", "lattice-proposal"])
        record = json.loads((fixture_file(root / "round-0000.json")).read_bytes())
        episode = handoff.inspect_episode(**record["sources"])
        self.assertTrue(episode["numerical"]["runs"])

    def test_both_candidate_feedback_boundaries_share_research_allocation(self):
        for allowance, final_action in ((None, "continue"), (0, "continue"),
                                        (1, "continue"), (2, "continue"), (2, "revise")):
            with self.subTest(allowance=allowance, final_action=final_action):
                calls, requested, continued = [], [], []

                def before(program, worker):
                    if program == "proposal-check" and set(worker.check_session.subject) == {"principle_binding"}:
                        worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": "# Explicit nonresult control\n"})
                        worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text({
                            "phase_assessment": "not_assessed", "checks": [{"id": "q", "role": "subject_claim",
                            "area": "mechanism", "status": "unresolved", "claim": "Selected research question",
                            "scope": "Transport control", "findings": "Preserve the unresolved premise."}]})})
                        worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt",
                            "evidence": ["inputs/" + json.loads(worker.check_session.resources["inputs/subject.json"])["principle_binding"]["name"]]})
                        return True
                    if program != "lattice-proposal" or worker.lattice_session.predecessor is None:
                        return False
                    previous = worker.lattice_session.predecessor
                    if previous["feedback_stage"] == "proposal_checks" and not requested:
                        requested.append(previous["origin"])
                        with self.assertRaises(WorkerRefused):
                            worker.dispatch('lattice-proposal.decide', {'action': 'research', 'reason': 'Use the bound candidate response instead.', 'sources': ['inputs/brief.md']})
                        worker.dispatch('lattice-proposal.decide', {'action': 'research', 'reason': 'TARGET_AWARE_RESEARCH_CANARY: investigate without changing the candidate.', 'candidate': candidate_ref(worker, 'previous'), 'sources': previous['required_feedback']})
                        if final_action == "revise":
                            worker.dispatch("lattice-proposal.write", {"name": "question.md", "text": "TARGET_AWARE_RESEARCH_CANARY"})
                            principle = worker.dispatch("lattice-proposal.principle", {"title": "Optional inquiry", "note": "question.md",
                                "decision": "propose", "reason": "Investigate the returned limitation.",
                                "claims": [{"id": "q", "statement": "Unresolved premise", "assumptions": [], "scope": "Transport only"}],
                                "sources": previous["required_feedback"], "feedback": []})
                            worker.dispatch('lattice-proposal.decide', {'action': 'check', 'candidate': candidate_ref(worker, 'previous'),
                                'reason': 'Check the explicit premise.', 'sources': previous['required_feedback'],
                                'checks': [{'subjects': {'principle_binding': principle['resource']}, 'question': 'Check the explicit premise.', 'resources': previous['required_feedback']}]})
                        return True
                    guide = read_feedback(worker)
                    if guide and guide.get("decision"):
                        continuation = guide["decision"]
                        raw = worker.lattice_session.resources[continuation["resource"]]
                        intent = json.loads(raw)
                        self.assertIn(intent["action"], {"research", "check"})
                        self.assertEqual(intent["candidate"]["sha256"], binding(worker.lattice_session.resources[candidate_ref(worker, "previous")])["sha256"])
                        self.assertEqual(len(intent["sources"]), len(previous["required_feedback"]))
                        continued.append(previous["feedback_stage"])
                        for ref in guide['reports']:
                            report = json.loads(worker.lattice_session.resources[ref['resource']])
                            self.assertEqual(report['checks'][0]['status'], 'unresolved')
                            self.assertEqual(report['phase_assessment'], 'not_assessed')
                    return False

                root = self.root / ("feedback-research-%s-%s" % (allowance, final_action))
                with patch.object(legacy_study_test_support, "prepare_lattice_task", side_effect=self.prepare_generation):
                    result = legacy_study_test_support.run_loop(root,
                        sources={"category_run": self.sources["category_run"], "validation": 1},
                        policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
                        initial=True, proposal_brief="Transport control of candidate-bound research.",
                        max_research_rounds=allowance, max_check_rounds=2, max_rounds=1,
                        launch=self.automatic_launcher(calls, before=before,
                            numerical_decisions=("research", final_action, "stop")))
                expected = ("research_continuation_required" if allowance is None else
                            "research_round_limit_reached" if allowance < 2 else "stopped_by_proposer")
                self.assertEqual(result["status"], expected, result)
                self.assertEqual(result["research_rounds_completed"], allowance or 0)
                self.assertEqual(len(continued), allowance or 0)
                numerical = [c for c in calls if c[0] == "numerical-study"]
                self.assertEqual(len(numerical), 0 if not allowance else 1 if allowance == 1 else 2)
                if not allowance:
                    from autotqft.realization import research_report
                    before = {p: fixture_file(p).read_bytes() for p in fixture_tree(root) }
                    report = fixture_file(research_report.write_loop_report(root, self.root/(root.name+'.md'))).read_text()
                    self.assertIn('TARGET\\_AWARE\\_RESEARCH\\_CANARY: investigate without changing the candidate.', report)
                    self.assertIn('Source formula', report)
                    self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})
                if allowance == 2:
                    first = json.loads((fixture_file(root / "round-0000.json")).read_bytes())
                    self.assertEqual(first["response"]["action"], "research")
                    last = json.loads((fixture_file(root / "round-0001.json")).read_bytes())
                    self.assertEqual(handoff.inspect_episode(**last["sources"])["candidate_summary"], result["candidate_summary"])
                    self.assertEqual([c[0] for c in calls].count("proposal-check"), 3 if final_action == "revise" else 1)
                    route = json.loads((fixture_file(root / "step-0001/route.json")).read_bytes())
                    self.assertEqual(route["history_studies"], 0 if final_action == "revise" else 1)

    def test_adverse_control_does_not_block_candidate_but_subject_failure_does(self):
        for role in ("subject_claim", "control", "diagnostic"):
            with self.subTest(role=role):
                calls = []
                def before(program, worker):
                    if program != "proposal-check":
                        return False
                    worker.dispatch("proposal-check.write", {"name": "mutation.json", "text": '{"coefficient":-3}'})
                    worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": "# Explicit routing control, no phase inference\n"})
                    row = {"id": "transcription", "role": role, "area": "source_fidelity", "status": "failed",
                           "claim": "The selected formula and action agree.", "scope": "Synthetic routing evidence", "findings": "Mismatch"}
                    if role != "subject_claim":
                        row["subject_resource"] = "drafts/mutation.json"
                    if role == "control":
                        row["expected_status"] = "failed"
                    worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text({
                        "phase_assessment": "not_assessed", "checks": [row]})})
                    worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt",
                        "evidence": ["inputs/model.json"]})
                    return True
                with patch.object(legacy_study_test_support, "prepare_lattice_task", side_effect=self.prepare_generation):
                    result = legacy_study_test_support.run_loop(self.root / ("role-route-" + role),
                        sources={"category_run": self.sources["category_run"], "validation": 1},
                        policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
                        initial=True, proposal_brief="Explicit subject routing control.",
                        max_check_rounds=1, max_rounds=0, launch=self.automatic_launcher(calls, before=before))
                self.assertEqual(result["status"], "definition_or_source_repair_required" if role == "subject_claim" else "stopped_by_proposer", result)
                self.assertEqual([c[0] for c in calls].count("numerical-study"), 0 if role == "subject_claim" else 1)

    def test_explicit_candidate_choice_does_not_require_optional_principle_checks(self):
        calls = []
        def before(program, worker):
            worker.dispatch("lattice-proposal.write", {"name": "question.md", "text": "Optional unresolved question."})
            worker.dispatch("lattice-proposal.principle", {
                "title": "Optional mechanism", "note": "question.md", "decision": "propose",
                "claims": [{"id": "q", "statement": "Unresolved", "assumptions": [], "scope": "Transport only"}],
                "reason": "Preserve a research question without making it a physical eligibility condition.",
                "sources": [], "feedback": []})
            return False
        launch = self.automatic_launcher(calls, before=before)
        run = self.root / "selected-model-with-question"
        launch("lattice-proposal", self.root / "proposal-input", run)
        before = len(calls)
        result = research_loop.run_lattice_research(self.root / "selected-route", research_run=run,
            max_rounds=0, launch=launch)
        self.assertEqual(result["status"], "candidate_response", result)
        self.assertEqual(result["decision"]["revision"], "r0001")
        self.assertEqual(result["pending_requests"], [])
        self.assertEqual(len(calls), before)

    def test_research_only_feedback_records_the_latest_episode_recovery_source(self):
        self.respond(self.author, "research")
        calls = []
        root = self.root / "research-only-stop"
        result = legacy_study_test_support.run_loop(root, sources=self.sources,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9},
            max_rounds=0, max_research_rounds=1, launch=self.loop_launcher(["stop"], calls))
        self.assertEqual(result["status"], "stopped_by_proposer", result)
        self.assertEqual(calls, ["lattice-proposal"])
        old = json.loads((fixture_file(root / result["last_completed_round"])).read_bytes())
        self.assertEqual(old["response"]["action"], "research")
        self.assertNotEqual(old["sources"]["feedback_run"], result["latest_episode_sources"]["feedback_run"])
        self.assertEqual(result["latest_research_run"], result["latest_episode_sources"]["feedback_run"])
        self.assertEqual(handoff.inspect_episode(**result["latest_episode_sources"])["decision"], "stop")

    def test_driver_executes_two_rounds_and_preserves_scoped_exit(self):
        before = {p: fixture_file(p).read_bytes() for name in ("proposal", "numerical", "first-comparison", "first-feedback")
                  for p in fixture_tree(self.root / name) }
        result, calls = self.run_loop("loop", ["continue", "stop"])
        self.assertEqual(calls, ["numerical-study", "target-comparison", "lattice-proposal"] * 2)
        self.assertEqual(result["additional_rounds_completed"], 2)
        self.assertEqual(result["status"], "stopped_by_proposer")
        self.assertEqual(result["stop_kind"], "pause")
        self.assertEqual(result["candidate_summary"]["summary"]["assessment"]["data_adequacy"], "INSUFFICIENT_DATA")
        record = json.loads((fixture_file(self.root / "loop/round-0002.json")).read_bytes())
        self.assertEqual(handoff.inspect_episode(**record["sources"])["candidate_summary"], result["candidate_summary"])
        prior = self.root / "loop/step-0002/feedback-input"
        self.assertIn(b"PRIOR_LATTICE_RESEARCH_CANARY", b"\n".join(read_task(prior)[1].values()))
        self.assertEqual(len(list((self.root / "loop").glob("round-*.json"))), 3)
        self.assertEqual(list((self.root / "loop").rglob('feedback-base')), [])
        self.assertEqual({p: fixture_file(p).read_bytes() for p in before}, before)

    def test_cohort_runs_declared_requests_and_retains_every_episode(self):
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root) }
        requests = [{'sources': self.sources, 'policy': {'max_dimension': 256, 'max_cells': 8,
                     'max_runs': count, 'quality_tolerance': 1e-9}, 'max_rounds': 1} for count in (1, 2)]
        calls = []
        result = legacy_study_test_support.run_cohort(self.root/'cohort', requests=requests,
            launch=self.loop_launcher(['stop', 'stop'], calls))
        self.assertEqual(result['status'], 'allocation_completed')
        self.assertEqual(result['unstarted'], [])
        self.assertEqual(calls, ['numerical-study', 'target-comparison', 'lattice-proposal']*2)
        for entry in result['entries']:
            record = json.loads((fixture_file(self.root/'cohort'/entry['entry']/'round-0001.json')).read_bytes())
            reopened = handoff.inspect_episode(**record['sources'])
            self.assertEqual(reopened['candidate_summary']['summary']['assessment']['data_adequacy'], 'INSUFFICIENT_DATA')
            self.assertEqual(entry['result']['status'], 'stopped_by_proposer')
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})

    def test_cohort_stops_operational_failure_without_resubmission(self):
        request = {'sources': self.sources, 'policy': {'max_dimension': 256, 'max_cells': 8,
                   'max_runs': 1, 'quality_tolerance': 1e-9}, 'max_rounds': 1}
        calls = []
        result = legacy_study_test_support.run_cohort(self.root/'failed-cohort', requests=[request, request],
            launch=self.loop_launcher([], calls, failure='numerical-study'))
        self.assertEqual(result['status'], 'stage_incomplete')
        self.assertEqual(result['unstarted'], ['entry-0002'])
        self.assertEqual(calls, ['numerical-study'])
        self.assertTrue((self.root/'failed-cohort/entry-0001/step-0001/route.json').is_file())
        self.assertFalse((self.root/'failed-cohort/entry-0002').exists())
        for name, changed in [('unknown', {**request, 'auth': 'not a scientific request'}),
                              ('missing', {'policy': request['policy']})]:
            with self.assertRaises(TypeError):
                legacy_study_test_support.run_cohort(self.root/name, requests=[request, changed], launch=lambda *_: 0)
            self.assertFalse((self.root/name).exists())
        for owner in ('category_run', 'proposal_run', 'numerical_run', 'comparison_run', 'feedback_run'):
            output = Path(self.sources[owner])/'forbidden-cohort'
            with self.assertRaisesRegex(ValueError, 'outside'):
                legacy_study_test_support.run_cohort(output, requests=[request], launch=lambda *_: 0)
            self.assertFalse(output.exists())

    def test_cohort_propagates_interruption_without_starting_the_next_candidate(self):
        request = {'sources': self.sources, 'policy': {'max_dimension': 256, 'max_cells': 8,
                   'max_runs': 1, 'quality_tolerance': 1e-9}, 'max_rounds': 1}
        calls = []
        ordinary = self.loop_launcher([], calls)
        def launch(program, task, run):
            ordinary(program, task, run)
            return 130
        result = legacy_study_test_support.run_cohort(self.root/'interrupted-cohort',
            requests=[request, request], launch=launch)
        self.assertEqual(result['status'], 'host_interrupted')
        self.assertEqual(result['unstarted'], ['entry-0002'])
        self.assertEqual(calls, ['numerical-study'])
        self.assertTrue(result['entries'][0]['result']['delivery_available'])
        self.assertFalse((self.root/'interrupted-cohort/entry-0002').exists())
        from autotqft.realization import research_report
        report = self.root/'interrupted-report.md'
        research_report.write_loop_report(self.root/'interrupted-cohort/entry-0001', report)
        self.assertIn('did not authorize automatic continuation', report.read_text())

    def test_linked_report_reopens_original_evidence_without_calculation(self):
        from autotqft.realization import dense_reference, research_report
        result, _ = self.run_loop('reported', ['stop'], rounds=1)
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root) }
        output = self.root/'derived/evidence.md'
        with patch.object(dense_reference, 'solve', side_effect=AssertionError('Rendering must not calculate')):
            research_report.write_loop_report(self.root/'reported', output)
        report = fixture_file(output).read_text()
        self.assertIn('INSUFFICIENT\\_DATA', report)
        self.assertIn('unavailable', report)
        self.assertIn('failed', report)
        self.assertIn('Historical study 1', report)
        self.assertIn('Separate target-aware interpretation', report)
        self.assertIn('pause', report)
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})
        self.assertEqual(result['status'], 'stopped_by_proposer')
        import re
        from urllib.parse import unquote
        for target in re.findall(r'\]\(([^)]+)\)', report):
            self.assertTrue((output.parent/unquote(target)).is_file(), target)
        for owner in ['reported', 'numerical', 'proposal', 'first-comparison', 'first-feedback']:
            with self.assertRaisesRegex(ValueError, 'outside'):
                research_report.write_loop_report(self.root/'reported', self.root/owner/'forbidden.md')
        with self.assertRaises(FileExistsError):
            research_report.write_loop_report(self.root/'reported', output)
        (fixture_file(self.root/'numerical/numerical/analysis.json')).write_text('{}')
        with self.assertRaises(ValueError):
            research_report.write_loop_report(self.root/'reported', self.root/'corrupt.md')
        self.assertFalse((self.root/'corrupt.md').exists())

    def test_initial_candidate_enters_the_same_loop_without_a_prior_episode(self):
        sources = {key: value for key, value in self.sources.items()
                   if key not in {"numerical_run", "comparison_run", "feedback_run"}}
        calls = []
        # A completed study may exhaust its own run limit while the driver
        # still has an independently allocated continuation round.
        policy = {"max_dimension": 256, "max_cells": 8, "max_runs": 1, "quality_tolerance": 1e-9}
        result = legacy_study_test_support.run_loop(self.root / "initial-loop", sources=sources, policy=policy,
            max_rounds=1, initial=True, launch=self.loop_launcher(["continue", "stop"], calls, initial=True))
        self.assertEqual(calls, ["numerical-study", "target-comparison", "lattice-proposal"] * 2)
        self.assertEqual(result["status"], "stopped_by_proposer")
        self.assertEqual(result["additional_rounds_completed"], 1)
        self.assertTrue(result["initial_study_completed"])
        first = self.root / "initial-loop/step-0000/numerical-input"
        self.assertEqual({p.name for p in first.iterdir()}, {"model.json", "policy.json"})
        second = self.root / "initial-loop/step-0001/numerical-input"
        self.assertEqual(len(json.loads((fixture_file(second / "history.json")).read_bytes())["studies"]), 1)
        for ordinal in (0, 1):
            record = json.loads((fixture_file(self.root / ("initial-loop/round-%04d.json" % ordinal))).read_bytes())
            episode = handoff.inspect_episode(**record["sources"])
            self.assertEqual(episode["candidate_summary"], record["candidate_summary"])
            self.assertEqual(len(episode["numerical"]["runs"]), policy["max_runs"])

    def test_fresh_research_receives_only_matching_original_numerical_history(self):
        old = self.sources['numerical_run']
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(Path(old)) }
        sources = {key: value for key, value in self.sources.items()
                   if key not in {'numerical_run', 'comparison_run', 'feedback_run'}}
        policy = {'max_dimension': 256, 'max_cells': 8, 'max_runs': 1, 'quality_tolerance': 1e-9}
        for change in (False, True):
            with self.subTest(change=change):
                selected = dict(sources)
                if change:
                    author = Worker(self.root/'changed-proposal', 'lattice-proposal',
                                    lattice_task=self.root/'proposal-input')
                    model = json.loads((fixture_file(self.root/'proposal/lattice/revisions/r0001/model.json')).read_bytes())
                    model['terms'][-1]['coefficient'] = 17
                    author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': json_text(model)})
                    author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Changed physical coupling control.'})
                    author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                        'assembly_notes': ['Same geometry, different Hamiltonian; prior states are not this study.']})
                    author.checkpoint()
                    selected.update(proposal_run=author.run_root,
                        checks=[self.check_report(author.run_root, 'r0001', 'changed-check.json')])
                root, calls = self.root/('fresh-changed' if change else 'fresh-same'), []
                result = legacy_study_test_support.run_loop(root, sources=selected, policy=policy,
                    max_rounds=0, initial=True, previous_numerical_run=old,
                    launch=self.loop_launcher(['stop'], calls, initial=True))
                self.assertEqual(result['status'], 'stopped_by_proposer', result)
                self.assertEqual(calls, ['numerical-study', 'target-comparison', 'lattice-proposal'])
                route = json.loads((fixture_file(root/'step-0000/route.json')).read_bytes())
                self.assertEqual(route['history_studies'], 0 if change else 1)
                if not change:
                    history = json.loads((fixture_file(root/'step-0000/numerical-input/history.json')).read_bytes())
                    self.assertEqual(history['studies'][0]['attempts'], [
                        {'plan': 'p0001', 'status': 'computed'}, {'plan': 'p0002', 'status': 'unavailable'}])
                    exposed = b'\n'.join(fixture_file(p).read_bytes() for p in (root/'step-0000/numerical-input').iterdir() if p.is_file())
                    self.assertNotIn(b'TARGET_AWARE_', exposed)
                    self.assertNotIn(b'conditional target data', exposed)
                request = json.loads((fixture_file(root/'initial-request.json')).read_bytes())
                self.assertEqual(request['previous_numerical_run'], str(Path(old).resolve()))
                round0 = json.loads((fixture_file(root/'round-0000.json')).read_bytes())
                episode = handoff.inspect_episode(**round0['sources'])
                self.assertEqual(episode['candidate_summary'], result['candidate_summary'])
        self.assertEqual({p: fixture_file(p).read_bytes() for p in original}, original)
        request = dict(sources=sources, policy=policy, max_rounds=0,
                       initial=True, previous_numerical_run=old)
        for entry in (legacy_study_test_support.run_loop, legacy_study_test_support.run_cohort):
            output = Path(old)/'forbidden-fresh-research'
            with self.assertRaisesRegex(ValueError, 'outside'):
                options = request if entry is legacy_study_test_support.run_loop else {'requests': [request]}
                entry(output, launch=lambda *_: self.fail('No launch inside original evidence.'), **options)
            self.assertFalse(output.exists())
        with self.assertRaisesRegex(ValueError, 'initial=True'):
            self.run_loop('ambiguous-history', previous_numerical_run=old)

    def test_fresh_numerical_research_refuses_original_informed_history(self):
        # Reconstruct a legacy producer using the historical format validator,
        # then exercise today's real reader and intake without this override.
        original_validator = numerical_program.validate_research
        with patch.object(numerical_program, 'validate_research',
                          side_effect=lambda value, **_: original_validator(value)), \
             patch('autotqft.realization.research_question.validate_research',
                   side_effect=lambda value, **_: original_validator(value)):
            self.prepare('informed-input', research={
                'question': 'Legacy supplied target hypothesis.', 'target_answers': 'supplied',
                'resources': {'hypothesis.txt': {'kind': 'reference',
                              'text': 'The supplied target predicts four ground states.'}}})
            previous = self.execute(task='informed-input', run='informed-run').run_root
        study = handoff.reopen_numerical(previous, self.numerical.numerical_session.document)
        self.assertEqual(json.loads(study['files']['inputs/research.json'])['target_answers'], 'supplied')
        sources = {key: value for key, value in self.sources.items()
                   if key not in {'numerical_run', 'comparison_run', 'feedback_run'}}
        root, calls = self.root/'fresh-restricted', []
        result = legacy_study_test_support.run_loop(root, sources=sources,
            policy={'max_dimension': 256, 'max_cells': 8, 'max_runs': 1, 'quality_tolerance': 1e-9},
            initial=True, previous_numerical_run=previous, max_rounds=0,
            launch=self.loop_launcher(['stop'], calls, initial=True))
        self.assertEqual(result['status'], 'stage_incomplete', result)
        self.assertEqual(result['stage'], 'prepare_initial')
        self.assertEqual(calls, [])
        self.assertFalse((root/'step-0000/numerical-input').exists())

    def test_initial_candidate_receives_a_completed_study_without_recomputation(self):
        sources = {key: value for key, value in self.sources.items()
                   if key not in {"numerical_run", "comparison_run", "feedback_run"}}
        calls = []
        result = legacy_study_test_support.run_loop(self.root / "initial-receive", sources=sources,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9},
            max_rounds=0, initial=True, completed_numerical_run=self.sources["numerical_run"],
            launch=self.loop_launcher(["continue"], calls, initial=True))
        self.assertEqual(calls, ["target-comparison", "lattice-proposal"])
        self.assertEqual(result["status"], "round_limit_reached")
        self.assertTrue(result["initial_study_completed"])
        self.assertEqual(result["additional_rounds_completed"], 0)

    def test_completed_step_continuation_preserves_jobs_and_prior_role_failures(self):
        sources = {key: value for key, value in self.sources.items()
                   if key not in {"numerical_run", "comparison_run", "feedback_run"}}
        calls = []
        result = legacy_study_test_support.run_loop(self.root / "interrupted", sources=sources,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9},
            max_rounds=0, initial=True, completed_numerical_run=self.sources["numerical_run"],
            launch=self.loop_launcher([], calls, initial=True, failure="target-comparison"))
        self.assertEqual(result["status"], "stage_incomplete")
        old = self.root / "interrupted/step-0000"
        before = {p: fixture_file(p).read_bytes() for name in ("interrupted", "numerical")
                  for p in fixture_tree(self.root / name) }
        inspected = research_loop.inspect_step(old)
        self.assertTrue(inspected["can_continue_after_numerics"])
        self.assertEqual(inspected["stages"]["target-comparison"]["status"], "not_frozen")
        self.assertIn('error_message', inspected['stages']['target-comparison'])
        def failed_preparation(*args, **kwargs):
            subprocess.run([sys.executable, '-c',
                "import sys;sys.stderr.write('comparison input staging failed');sys.exit(19)"],
                capture_output=True, check=True)
        with patch.object(handoff, 'prepare_comparison_task', side_effect=failed_preparation):
            failed = research_loop.continue_completed_step(self.root/'preparation-failed', step=old,
                launch=lambda *_: self.fail('Failed preparation cannot launch a role.'))
        self.assertEqual(failed['status'], 'stage_incomplete')
        self.assertEqual(failed['exit_code'], 19)
        self.assertEqual(failed['error_message'], 'comparison input staging failed')
        self.assertEqual({p: fixture_file(p).read_bytes() for p in before}, before)
        calls = []
        second = research_loop.continue_completed_step(self.root / "second", step=old,
            launch=self.loop_launcher([], calls, initial=True, failure="lattice-proposal"))
        self.assertEqual(second["status"], "stage_incomplete")
        self.assertEqual(calls, ["target-comparison", "lattice-proposal"])
        self.assertTrue(research_loop.inspect_step(self.root / "second")["can_continue_after_numerics"])
        calls = []
        final = research_loop.continue_completed_step(self.root / "third", step=self.root / "second",
            launch=self.loop_launcher(["stop"], calls, initial=True))
        self.assertEqual(final["status"], "episode_frozen", final)
        self.assertEqual(calls, ["lattice-proposal"])
        self.assertEqual(final["sources"]["numerical_run"], str(self.sources["numerical_run"].resolve()))
        self.assertEqual(final["sources"]["comparison_run"], str((self.root / "second/comparison-run").resolve()))
        self.assertEqual({p: fixture_file(p).read_bytes() for p in before}, before)
        handoff.inspect_episode(**final["sources"])
        # Even the final complete step can be reopened with no model call.
        again = research_loop.continue_completed_step(self.root / "fourth", step=self.root / "third",
            launch=lambda *args: self.fail("Completed roles must not launch again."))
        self.assertEqual(again["status"], "episode_frozen", again)

    def test_step_continuation_rejects_nested_evidence_before_any_write(self):
        result, _ = self.run_loop('placement-control', failure='lattice-proposal')
        self.assertEqual(result['status'], 'stage_incomplete')
        step = self.root/'placement-control/step-0001'
        inspected = research_loop.inspect_step(step)
        owners = {step.resolve(), Path(inspected['selection']['research_origin']).resolve(),
                  *(Path(value).resolve() for key, value in inspected['selection']['sources'].items()
                    if key.endswith('_run') or key == 'category_root'),
                  *(Path(stage['run']).resolve() for stage in inspected['stages'].values() if 'run' in stage)}
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root) }
        for owner in owners:
            output = owner/'nested-continuation'
            with self.subTest(owner=owner.name):
                with self.assertRaisesRegex(ValueError, 'outside .*original'):
                    research_loop.continue_completed_step(output, step=step,
                        launch=lambda *_: self.fail('Invalid placement must not start a role.'))
                self.assertFalse(output.exists())
        self.assertEqual({p: fixture_file(p).read_bytes() for p in fixture_tree(self.root) }, before)

    def test_incomplete_numerics_cannot_be_resubmitted_by_step_continuation(self):
        result, calls = self.run_loop("not-computed", failure="numerical-study")
        self.assertEqual(result["status"], "stage_incomplete")
        step = self.root / "not-computed/step-0001"
        self.assertFalse(research_loop.inspect_step(step)["can_continue_after_numerics"])
        with self.assertRaisesRegex(ValueError, "existing jobs"):
            research_loop.continue_completed_step(self.root / "refused", step=step,
                launch=lambda *args: self.fail("An incomplete numerical study is not a new-job request."))
        self.assertFalse((self.root / "refused").exists())

    def test_preflight_reports_optional_absence_without_a_scientific_or_network_call(self):
        with patch("autotqft.realization.research_loop.subprocess.run", return_value=SimpleNamespace(returncode=0)) as executed, \
             patch.object(Path, "is_file", return_value=True), \
             patch("autotqft.realization.research_loop.shutil.which", return_value="available"), \
             patch("autotqft.backends.confined.execution_capability", return_value={"available": False}):
            ready = research_loop.preflight()
            self.assertEqual(ready["status"], "ready")
            self.assertTrue(ready['checks']['dsh_cli_load'])
            self.assertFalse(ready["optional_capabilities"]["confined_python"])
            self.assertIn("compare_quantity", ready["roles"]["target-comparison"]["verbs"])
            self.assertEqual(research_loop.preflight(required_capabilities=["confined_python"])["status"], "not_ready")
            for call in executed.call_args_list:
                self.assertNotIn("--run-root", call.args[0])
            self.assertEqual(research_loop.preflight(repository=self.root)["status"], "not_ready")
            executed.side_effect = lambda args, **kwargs: SimpleNamespace(returncode=1 if args[-1] == '--help' else 0)
            broken = research_loop.preflight()
            self.assertTrue(broken['checks']['dsh_executable'])
            self.assertTrue(broken['checks']['launcher_import'])
            self.assertFalse(broken['checks']['dsh_cli_load'])
            self.assertEqual(broken['status'], 'not_ready')
            executed.side_effect = lambda args, **kwargs: SimpleNamespace(
                returncode=1 if args[-1].endswith('/packages/bundle/package.json') else 0)
            broken = research_loop.preflight()
            self.assertTrue(broken['checks']['launcher_import'])
            self.assertTrue(broken['checks']['dsh_cli_load'])
            self.assertTrue(broken['checks']['host_tool_schemas'])
            self.assertFalse(broken['checks']['bundle_imports'])
            self.assertEqual(broken['status'], 'not_ready')

    def test_paused_numerics_resume_into_the_original_step_without_repeating_a_solve(self):
        calls = []
        def pause(program, task, run):
            calls.append(program)
            self.assertEqual(program, "numerical-study")
            worker = Worker(run, program, numerical_task=task)
            worker.dispatch("numerical-study.pause", {"reason": "Retain the question until a useful next experiment is selected."})
            worker.checkpoint(); worker.close()
            return 0
        policy = {"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9}
        root = self.root / "pause-loop"
        result = legacy_study_test_support.run_loop(root, sources=self.sources, policy=policy,
            max_rounds=1, launch=pause)
        self.assertEqual(result["status"], "numerical_research_paused", result)
        self.assertEqual(calls, ["numerical-study"])
        step = root / result["pending_step"]
        self.assertFalse(research_loop.inspect_step(step)["can_continue_after_numerics"])
        resumed = Worker(self.root / "resumed", "numerical-study", numerical_task=result["numerical_task"],
                         numerical_context=result["numerical_context"])
        resumed.dispatch("numerical-study.create_experiment", {"shape": [1, 1], "reason": "A newly selected finite question."})
        resumed.dispatch("numerical-study.run", {"experiment_id": "p0001"})
        resumed.dispatch("numerical-study.analyze", {"observations": "Finite evidence.",
            "limitations": "No bulk claim.", "next_questions": "No more work in this control."})
        resumed.checkpoint(); resumed.close()
        self.assertTrue(research_loop.inspect_step(step, numerical_run=resumed.run_root)["can_continue_after_numerics"])
        calls.clear()
        continued = research_loop.continue_completed_step(self.root / "after-pause", step=step,
            numerical_run=resumed.run_root, launch=self.loop_launcher(["stop"], calls))
        self.assertEqual(continued["status"], "episode_frozen", continued)
        self.assertEqual(calls, ["target-comparison", "lattice-proposal"])
        self.assertFalse(research_loop.inspect_step(step)["can_continue_after_numerics"])

    def test_paused_numerics_and_interrupted_feedback_continue_as_one_episode(self):
        def pause(program, task, run):
            self.assertEqual(program, 'numerical-study')
            worker = Worker(run, program, numerical_task=task)
            worker.dispatch('numerical-study.pause', {'reason': 'Retain an unfinished numerical question.'})
            worker.checkpoint(); worker.close()
            return 17
        paused = legacy_study_test_support.run_loop(self.root / 'paused-loop', sources=self.sources, max_rounds=1, launch=pause,
            policy={'max_dimension': 256, 'max_cells': 8, 'max_runs': 2, 'quality_tolerance': 1e-9})
        self.assertEqual(paused['status'], 'numerical_research_paused', paused)
        worker = Worker(self.root / 'numerical-resumed', 'numerical-study', numerical_task=paused['numerical_task'],
                        numerical_context=paused['numerical_context'])
        worker.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'reason': 'Tiny physical continuation control.'})
        worker.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
        worker.dispatch('numerical-study.analyze', {'observations': 'A finite spectrum.', 'limitations': 'No phase claim.',
                        'next_questions': 'Independent comparison and feedback.'})
        worker.checkpoint(); worker.close()
        numerical_before = {p: fixture_file(p).read_bytes() for p in fixture_tree(worker.numerical_session.root) }
        launches = []
        ordinary = self.loop_launcher(['stop'], launches)
        def interrupt(program, task, run):
            if program != 'lattice-proposal':
                return ordinary(program, task, run)
            launches.append(program)
            author = Worker(run, program, lattice_task=task)
            author.checkpoint()
            store = author.lattice_session._store
            def publish(key, raw):
                store(key, raw)
                if key == 'research/0001/record.json':
                    raise KeyboardInterrupt('Before response registration')
            with patch.object(author.lattice_session, '_store', side_effect=publish):
                self.respond(author, 'stop')
            self.fail('The interrupted writer returned normally')
        downstream = self.root / 'downstream'
        result = research_loop.continue_completed_step(downstream, step=self.root / 'paused-loop' / paused['pending_step'],
                                                      numerical_run=worker.run_root, launch=interrupt)
        self.assertEqual(result['status'], 'host_interrupted', result)
        self.assertEqual(launches, ['target-comparison', 'lattice-proposal'])
        partial = downstream / 'lattice-run'
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(partial) }
        comparison = handoff.reopen_comparison(downstream / 'comparison-run')
        resumed_calls = []
        def resume(program, task, run):
            resumed_calls.append(program)
            self.assertEqual(program, 'lattice-proposal')
            author = Worker(run, program, lattice_task=task, lattice_context=partial)
            self.respond(author, 'stop'); author.checkpoint(); author.close()
            return 0
        final = research_loop.continue_completed_step(self.root / 'finished', step=downstream, launch=resume)
        self.assertEqual(final['status'], 'episode_frozen', final)
        self.assertEqual(resumed_calls, ['lattice-proposal'])
        self.assertEqual(numerical_before, {p: fixture_file(p).read_bytes() for p in numerical_before})
        self.assertEqual(original, {p: fixture_file(p).read_bytes() for p in fixture_tree(partial) })
        self.assertEqual(comparison, handoff.reopen_comparison(downstream / 'comparison-run'))

    def test_completed_role_delivery_survives_late_exit_without_ignoring_interruption(self):
        roles = ['numerical-study', 'target-comparison', 'lattice-proposal']
        for role in roles:
            for code in (17, 130):
                with self.subTest(role=role, code=code):
                    calls = []
                    ordinary = self.loop_launcher(['stop'], calls)
                    def launch(program, task, run):
                        result = ordinary(program, task, run)
                        return code if program == role else result
                    result = legacy_study_test_support.run_loop(self.root / (role + str(code)),
                        sources=self.sources, max_rounds=1, launch=launch,
                        policy={'max_dimension': 256, 'max_cells': 8, 'max_runs': 2, 'quality_tolerance': 1e-9})
                    self.assertEqual(result['status'], 'stopped_by_proposer' if code == 17
                                     else 'host_interrupted', result)
                    self.assertEqual(calls, roles if code == 17 else roles[:roles.index(role)+1])
                    if code == 130:
                        self.assertTrue(result['delivery_available'])

    def test_launch_failure_preserves_only_a_verified_research_pause(self):
        for corrupt in (False, True):
            with self.subTest(corrupt=corrupt):
                calls = []
                def pause(program, task, run):
                    calls.append(program)
                    worker = Worker(run, program, numerical_task=task)
                    worker.dispatch('numerical-study.pause', {
                        'reason': 'Preserve accepted research despite a subsequent launcher failure.',
                        'resources': ['inputs/model.json']})
                    worker.checkpoint(); worker.close()
                    if corrupt:
                        path = worker.numerical_session.root / 'inputs/model.json'
                        fixture_file(path).write_bytes(fixture_file(path).read_bytes() + b' ')
                    return 17
                result = legacy_study_test_support.run_loop(self.root / ('pause-failure-' + str(corrupt)),
                    sources=self.sources, max_rounds=1, launch=pause,
                    policy={'max_dimension': 256, 'max_cells': 8, 'max_runs': 2, 'quality_tolerance': 1e-9})
                self.assertEqual(calls, ['numerical-study'])
                self.assertEqual(result['launch_returncode'], 17)
                self.assertEqual(result['additional_rounds_completed'], 0)
                if corrupt:
                    self.assertEqual(result['status'], 'stage_incomplete')
                    self.assertNotIn('numerical_context', result)
                else:
                    self.assertEqual(result['status'], 'numerical_research_paused')
                    resumed = Worker(self.root / 'after-pause-failure', 'numerical-study',
                        numerical_task=result['numerical_task'], numerical_context=result['numerical_context'])
                    self.addCleanup(resumed.close)
                    self.assertIsNone(resumed.numerical_session.ledger.get('research_pause'))
                    self.assertIsNone(resumed.numerical_session.ledger['analysis'])

    def test_initial_repair_or_incomplete_stage_cannot_invent_a_completed_round(self):
        sources = {key: value for key, value in self.sources.items()
                   if key not in {"numerical_run", "comparison_run", "feedback_run"}}
        policy = {"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9}
        bad_check = self.check_report(self.root / "proposal", "r0001", "initial-bad-check.json", status="failed")
        for name, selected, failure, status, expected_calls in (
                ("repair", dict(sources, checks=[bad_check]), None, "definition_or_source_repair_required", []),
                ("no-check", dict(sources, checks=[]), None, "candidate_checks_required", []),
                ("interrupted", sources, "numerical-study", "stage_incomplete", ["numerical-study"])):
            calls = []
            result = legacy_study_test_support.run_loop(self.root / name, sources=selected, policy=policy,
                max_rounds=0, initial=True, launch=self.loop_launcher([], calls, failure=failure, initial=True))
            self.assertEqual((result["status"], calls), (status, expected_calls))
            self.assertFalse(result["initial_study_completed"])
            self.assertIsNone(result["candidate_summary"])
            self.assertIsNone(result["last_completed_round"])
            self.assertFalse((self.root / name / "round-0000.json").exists())
            request = json.loads((fixture_file(self.root / name / "initial-request.json")).read_bytes())
            self.assertEqual(request["sources"]["checks"], [str(p.resolve()) for p in selected["checks"]])
            self.assertEqual(request["policy"], policy)
            self.assertEqual(request["sources"]["proposal_run"], str(sources["proposal_run"].resolve()))
        with self.assertRaisesRegex(ValueError, "without mixing"):
            legacy_study_test_support.run_loop(self.root / "mixed-initial", sources=self.sources,
                policy=policy, max_rounds=0, initial=True, launch=lambda *args: 0)

    def test_driver_limit_is_operational_and_never_accepts_the_candidate(self):
        result, calls = self.run_loop("zero", rounds=0)
        self.assertEqual(calls, [])
        self.assertEqual(result["status"], "round_limit_reached")
        result, calls = self.run_loop("one", ["continue"], rounds=1)
        self.assertEqual(len(calls), 3)
        self.assertEqual(result["status"], "round_limit_reached")
        self.assertEqual(result["response"]["action"], "study")
        self.assertFalse((self.root / "one/step-0002").exists())

    def test_driver_waits_for_revision_checks_and_retains_failed_launch(self):
        self.respond(self.author, "revise")
        result, calls = self.run_loop("revision")
        self.assertEqual((result["status"], calls), ("research_continuation_required", []))
        result, calls = self.run_loop("checks", successor_revision="r0001")
        self.assertEqual((result["status"], calls), ("research_continuation_required", []))
        self.respond(self.author, "continue")
        for stage in ("numerical-study", "target-comparison", "lattice-proposal"):
            result, calls = self.run_loop(stage, failure=stage)
            self.assertEqual(result["status"], "stage_incomplete")
            self.assertEqual(result["stage"], stage)
            self.assertEqual(result["launch_returncode"], 17)
            self.assertEqual(result["additional_rounds_completed"], 0)
            self.assertEqual(calls[-1], stage)
            self.assertTrue((self.root / stage / "step-0001" / (stage + ".json")).is_file())
            self.assertFalse((self.root / stage / "step-0002").exists())

    def test_driver_requires_frozen_outputs_even_after_successful_process_exit(self):
        result = legacy_study_test_support.run_loop(self.root / "empty", sources=self.sources,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9},
            max_rounds=1, launch=lambda *_: 0)
        self.assertEqual(result["status"], "stage_incomplete")
        self.assertEqual(result["stage"], "numerical-study")
        self.assertEqual(result["additional_rounds_completed"], 0)

    def test_driver_consumes_only_an_exact_completed_followup_without_recomputation(self):
        self.prepare(); self.execute()
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root / "next") }
        result, calls = self.run_loop("completed", ["stop"], completed_numerical_run=self.root / "next")
        self.assertEqual(calls, ["target-comparison", "lattice-proposal"])
        self.assertEqual(result["additional_rounds_completed"], 1)
        self.assertEqual(result["status"], "stopped_by_proposer")
        self.assertFalse((self.root / "completed/step-0001/numerical-run").exists())
        self.assertEqual({p: fixture_file(p).read_bytes() for p in before}, before)
        result, calls = self.run_loop("old-completed", completed_numerical_run=self.root / "numerical")
        self.assertEqual(calls, [])
        self.assertEqual(result["status"], "stage_incomplete")
        self.assertEqual(result["stage"], "numerical-study")
        result, calls = self.run_loop("missing-completed", completed_numerical_run=self.root / "missing")
        self.assertEqual((result["status"], calls), ("stage_incomplete", []))

    def test_retired_cli_refuses_initial_and_followup_before_launch(self):
        from contextlib import redirect_stderr
        import io
        for initial in (False, True):
            args = ['research_loop', '--category-root', str(self.root/'category'),
                    '--output', str(self.root/'retired-cli')]
            if initial:
                args.append('--initial')
            with self.subTest(initial=initial), patch('sys.argv', args), \
                    redirect_stderr(io.StringIO()), patch.object(research_loop, 'make_launcher') as launch:
                with self.assertRaises(SystemExit) as refused:
                    research_loop.main()
                self.assertEqual(refused.exception.code, 2)
                launch.assert_not_called()
                self.assertFalse((self.root/'retired-cli').exists())

    def test_second_continuation_preserves_both_studies_without_nested_history(self):
        self.prepare(); self.execute()
        self.sources["numerical_run"] = self.root / "next"
        self.author = self.compare_and_respond("second", "continue")
        route = self.prepare("second-next-input")
        self.assertEqual(route["history_studies"], 2)
        history = json.loads((fixture_file(self.root / "second-next-input/history.json")).read_bytes())
        self.assertEqual([len(s["attempts"]) for s in history["studies"]], [2, 1])
        self.assertTrue(all("inputs/history.json" not in s["files"] for s in history["studies"]))
        worker = Worker(self.root / "second-next", "numerical-study", numerical_task=self.root / "second-next-input")
        self.assertEqual(len(worker.dispatch("numerical-study.describe", {})["history"]), 2)
        history["studies"].pop(0)
        with self.assertRaisesRegex(ValueError, "earlier studies"):
            numerical_program.validate_history(history, worker.numerical_session.document)

    def test_stop_and_unsubmitted_revision_do_not_create_numerical_tasks(self):
        for decision, status in (("stop", "stopped_by_proposer"), ("revise", "research_continuation_required")):
            self.respond(self.author, decision)
            result = self.prepare(decision)
            self.assertEqual(result["status"], status)
            self.assertFalse(result["task_created"])
            self.assertFalse((self.root / decision).exists())
        self.assertEqual(len(result["episode"]["feedback"]["research"]), 3)

    def test_revised_model_needs_its_own_checks_and_starts_fresh_history(self):
        self.respond(self.author, "revise")
        original = self.root / "proposal/lattice/revisions/r0001"
        model = json.loads((fixture_file(original / "model.json")).read_bytes())
        model["terms"][-1]["coefficient"] = 4
        self.author.dispatch("lattice-proposal.write", {"name": "model.json", "text": json_text(model)})
        self.author.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Revised density formula, separately checked scope required."})
        self.author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
            "assembly_notes": ["A changed-operator routing control."], "predecessor": "previous",
            "change_reason": "Change the density coefficient; prior numerical evidence belongs to the original H."})
        self.author.checkpoint()
        self.respond(self.author, "revise", successor_revision="r0001")
        with self.assertRaisesRegex(ValueError, "model/source"):
            self.prepare(successor_revision="r0001", successor_checks=[self.check])
        revised_check = self.check_report(self.sources["feedback_run"], "r0001", "revised-check.json")
        result = self.prepare(successor_revision="r0001", successor_checks=[revised_check])
        self.assertEqual(result["history_studies"], 0)
        self.assertFalse((self.root / "next-input/history.json").exists())
        worker = self.execute()
        self.assertEqual(worker.numerical_session.document["terms"][-1]["coefficient"], 4)
        self.assertEqual(handoff.reopen_followup(result, self.root / "next")["attempts"][0]["status"], "computed")

    def test_source_counterexample_blocks_continuation_but_mechanism_failure_does_not(self):
        self.assertTrue(self.prepare("mechanism-failure-input")["task_created"])
        self.check_report(self.root / "proposal", "r0001", "source-failed.json", status="failed")
        self.sources["checks"] = [self.root / "source-failed.json"]
        self.compare_and_respond("source-failed", "continue")
        result = self.prepare()
        self.assertEqual(result["status"], "definition_or_source_repair_required")
        self.assertFalse((self.root / "next-input").exists())

    def test_old_run_and_unprepared_inputs_are_not_an_executed_followup(self):
        result = self.prepare()
        with self.assertRaisesRegex(ValueError, "prepared numerical input"):
            handoff.reopen_followup(result, self.root / "numerical")
        worker = self.execute(unavailable=True)
        done = handoff.reopen_followup(result, self.root / "next")
        self.assertEqual(done["attempts"], [{"plan": "p0001", "status": "unavailable"}])
        worker.ledger["numerical_study"]["analysis"] = None; worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "freeze"):
            handoff.reopen_followup(result, self.root / "next")

    def test_target_payload_missing_failure_and_changed_history_are_refused(self):
        self.prepare()
        raw = (fixture_file(self.root / "next-input/history.json")).read_bytes()
        physical = json.loads((fixture_file(self.root / "next-input/model.json")).read_bytes())
        cases = []
        item = json.loads(raw); item["studies"][0]["files"]["comparison.json"] = "TARGET_AWARE_CANARY"; cases.append(item)
        item = json.loads(raw); item["studies"][0]["runs"].pop(); cases.append(item)
        item = json.loads(raw); item["studies"][0]["files"]["analysis.json"] += " "; cases.append(item)
        item = json.loads(raw); item["studies"].append(deepcopy(item["studies"][0])); cases.append(item)
        for item in cases:
            with self.subTest(case=len(json_text(item))):
                with self.assertRaises(ValueError): numerical_program.validate_history(item, physical)

    def test_episode_rejects_omitted_checks_altered_response_and_wrong_category(self):
        self.sources["checks"] = []
        with self.assertRaisesRegex(ValueError, "scoped checks"):
            handoff.inspect_episode(**self.sources)
        self.sources["checks"] = [self.check]
        self.sources["validation"] = 2
        # This suite mocks the category owner for transport-only controls.
        # Model its real refusal; a fixed one-row return bypasses the owner's
        # input check. Actual ordinal checks run in the category research tests.
        with patch("autotqft.realization.category_handoff.inspect_category_run",
                   side_effect=ValueError("Select a recorded category validation explicitly.")), \
                self.assertRaisesRegex(ValueError, "validation"):
            handoff.inspect_episode(**self.sources)
        self.sources["validation"] = 1
        response = self.sources["feedback_run"] / "lattice/research/0001/record.json"
        row = json.loads(fixture_file(response).read_bytes()); row["action"] = "stop"
        fixture_file(response).write_text(json_text(row))
        with self.assertRaisesRegex(ValueError, "Changed (research artifact|selected candidate resource)"):
            handoff.inspect_episode(**self.sources)

    def test_feedback_research_payloads_are_reopened_and_stay_target_aware(self):
        self.author.dispatch("lattice-proposal.write", {
            "name": "rationale.md", "text": "TARGET_AWARE_RESEARCH_NOTE: supporting argument, not evidence.",
            "freeze": True})
        self.author.checkpoint()
        episode = handoff.inspect_episode(**self.sources)
        self.assertEqual(len(episode["feedback"]["research"]), 2)
        self.assertEqual(episode["feedback"]["request_errors"], [])
        self.prepare()
        for path in (self.root / "next-input").rglob('*'):
            if path.is_file():
                self.assertNotIn(b"TARGET_AWARE_RESEARCH_NOTE", fixture_file(path).read_bytes())
        note = self.sources["feedback_run"] / "lattice/research/0002/rationale.md"
        fixture_file(note).write_text("Changed argument after feedback.")
        with self.assertRaisesRegex(ValueError, "Changed (research artifact|selected candidate resource)"):
            handoff.inspect_episode(**self.sources)
        fixture_file(note).unlink()
        with self.assertRaisesRegex(ValueError, "Missing research artifact"):
            self.prepare("missing-note-input")


if __name__ == "__main__":
    unittest.main()
