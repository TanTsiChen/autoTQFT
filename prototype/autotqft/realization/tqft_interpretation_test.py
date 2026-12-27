"""Exact controls for the supported physical interpretation, without eigensolves."""

from copy import deepcopy
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import tempfile
import unittest
from unittest.mock import patch

from autotqft.verification.tqft import (
    PROFILE, FOURTH_ROOT_PROFILE, SELF_DUAL_PROFILE, UNITARY_SELF_DUAL_PROFILE, POINTED_PROFILE,
    FERMIONIC_POINTED_PROFILE, MATRIX_PROFILE,
    derive_pointed, derive_self_dual,
    pointed_v4_genus_dimension)
from autotqft.realization.tqft_interpretation import interpret_category_input
from autotqft.verification import tqft as MATH
from autotqft.search import pointed_quadratic
from autotqft.search.pointed_quadratic import BICHARACTER as pointed_bicharacter
from autotqft.evidence import category as CATEGORY_PROOF


def presentation(code):
    parameter = next(p for p in pointed_bicharacter.all_parameters()
                     if p["body"]["matrix_code"] == code)
    return pointed_bicharacter.construct(parameter)["body"]["spec"]


def phase(exponent):
    return ({"rat": [1, 1]},
            {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2},
            {"rat": [-1, 1]},
            {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 1})[exponent % 4]


def interpreted_phase(exponent):
    return (1 if exponent % 4 == 0 else -1) if exponent % 2 == 0 else phase(exponent)


def cyclic_four_presentation():
    """Pointed C4 with q(a)=exp(pi*i*a*a/4), not a production constructor."""
    def eighth(k):
        return (phase(k//2) if k % 2 == 0 else
                {'coeffs': [1, 0, 0, 0, 1], 'root_order': 'real_imag_lex_exact@v1',
                 'root_index': {5: 1, 3: 2, 7: 3, 1: 4}[k % 8]})
    return {'schema': 'spec@v3', 'indexing': 'scalar@v1', 'ring': 'test', 'cat': 'not_dispatch',
            'labels': list(map(str, range(4))), 'unit': '0', 'multiplicity_free': True,
            'unrecognised': [],
            'N': [[str(a), str(b), str((a+b) % 4), 1] for a in range(4) for b in range(4)],
            'F': {'|'.join(map(str, (a, b, c, (a+b+c) % 4, (a+b) % 4, (b+c) % 4))):
                  phase(2*a*((b+c)//4)) for a in range(1, 4) for b in range(1, 4) for c in range(1, 4)},
            'R': {'|'.join(map(str, (a, b, (a+b) % 4))): eighth(a*b)
                  for a in range(1, 4) for b in range(1, 4)}}


def cyclic_sixth_root_presentation(n=6, k=1):
    """Independent strict cyclic bicharacter control, n dividing six."""
    from itertools import product
    roots = [{'rat': [1, 1]},
             {'coeffs': [1, -1, 1], 'root_order': 'real_imag_lex_exact@v1', 'root_index': 2},
             {'coeffs': [1, 1, 1], 'root_order': 'real_imag_lex_exact@v1', 'root_index': 2},
             {'rat': [-1, 1]},
             {'coeffs': [1, 1, 1], 'root_order': 'real_imag_lex_exact@v1', 'root_index': 1},
             {'coeffs': [1, -1, 1], 'root_order': 'real_imag_lex_exact@v1', 'root_index': 1}]
    assert n in (2, 3, 6)
    return {'schema': 'spec@v3', 'indexing': 'scalar@v1', 'unit': '0',
            'labels': list(map(str, range(n))), 'multiplicity_free': True, 'unrecognised': [],
            'N': [[str(a), str(b), str((a+b) % n), 1] for a, b in product(range(n), repeat=2)],
            'F': {'|'.join(map(str, (a, b, c, (a+b+c) % n, (a+b) % n, (b+c) % n))): {'rat': [1, 1]}
                  for a, b, c in product(range(1, n), repeat=3)},
            'R': {'|'.join(map(str, (a, b, (a+b) % n))): deepcopy(roots[(6*k*a*b//n) % 6])
                  for a, b in product(range(1, n), repeat=2)}}


def semion_fermion_presentation():
    """sVec times semion with nontrivial F, in explicit C2 x C2 coordinates."""
    from itertools import product
    labels = ['00', '01', '10', '11']
    add = lambda a, b: ''.join(str(int(x)^int(y)) for x, y in zip(a, b))
    return {'schema': 'spec@v3', 'indexing': 'scalar@v1', 'unit': '00', 'labels': labels,
            'multiplicity_free': True, 'unrecognised': [],
            'N': [[a, b, add(a, b), 1] for a, b in product(labels, repeat=2)],
            'F': {'|'.join((a, b, c, add(add(a, b), c), add(a, b), add(b, c))):
                  phase(2*int(a[0])*int(b[0])*int(c[0]))
                  for a, b, c in product(labels[1:], repeat=3)},
            'R': {'|'.join((a, b, add(a, b))): phase(int(a[0])*int(b[0])+2*int(a[1])*int(b[1]))
                  for a, b in product(labels[1:], repeat=2)}}


class FermionicPointedInterpretationTest(unittest.TestCase):
    def interpret(self, spec, **options):
        return derive_pointed(spec, profile=FERMIONIC_POINTED_PROFILE, **options)

    def verify(self, spec):
        from autotqft.verification.category import verify
        result = verify(json.dumps(spec).encode(), braided=True)
        self.assertEqual(result.outcome, 'PROVED', result.checks)

    def test_complete_controls_and_independent_quotient_arithmetic(self):
        from itertools import product
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact
        for spec in (cyclic_sixth_root_presentation(2), cyclic_sixth_root_presentation(),
                     cyclic_sixth_root_presentation(k=5), semion_fermion_presentation()):
            self.verify(spec)
            original = deepcopy(spec)
            result = self.interpret(spec)
            self.assertEqual(result['status'], 'interpreted', result)
            self.assertEqual(spec, original)
            data, reduced = result['derived_data'], result['derived_data']['reduced']
            self.assertEqual(result['physical_scope']['type'], 'fermionic_super_modular')
            self.assertEqual(result['physical_scope']['spin_TQFT'], 'not_specified')
            self.assertEqual(set(data['transparent_simple_objects']), {spec['unit'], data['local_fermion']})
            self.assertFalse(result['checks']['coherence_reverified'])
            reps, q = reduced['representatives'], len(reduced['representatives'])
            field = sp.QQ.algebraic_field(sp.exp(2*sp.pi*sp.I/24))
            decode = lambda raw: field.from_sympy(exact.decode(raw))
            s = [[decode(raw) for raw in row] for row in reduced['normalized_S']]
            theta2 = list(map(decode, reduced['twist_squares']))
            fusion = {(a, b): c for a, b, c, n in spec['N'] if n}
            r = lambda a, b: field.one if spec['unit'] in (a, b) else decode(spec['R'][f'{a}|{b}|{fusion[a,b]}'])
            sqrt_q = field.from_sympy(sp.sqrt(q))
            # Independent full quotient contraction, not the production cubic character proof.
            for i, j, k in product(range(q), repeat=3):
                dual_k = reps.index(reduced['duals'][k])
                coefficient = sum((s[i][l]*s[j][l]*s[dual_k][l]/s[0][l] for l in range(q)), field.zero)
                self.assertEqual(coefficient, field.one*int(reduced['fusion_table'][i][j] == reps[k]))
            for i, (a, af) in enumerate(data['fermion_pairs']):
                self.assertEqual(theta2[i], r(a, a)**2)
                self.assertEqual(theta2[i], r(af, af)**2)
                for j, (b, bf) in enumerate(data['fermion_pairs']):
                    for x, y in product((a, af), (b, bf)):
                        self.assertEqual(s[i][j]*r(x, y)*r(y, x)*sqrt_q, field.one)
            for forbidden in ('normalized_S', 'topological_T', 'closed_surface_ground_space',
                              'topological_entanglement_entropy', 'chiral_central_charge_mod_8'):
                self.assertNotIn(forbidden, data)
            self.assertNotIn('twists', reduced)

    def test_boson_larger_center_and_nontransparent_fermion_are_not_svec_center(self):
        for spec in (cyclic_sixth_root_presentation(2, 0), cyclic_sixth_root_presentation(6, 0),
                     cyclic_sixth_root_presentation(3, 2), presentation('0010')):
            self.verify(spec)
            result = self.interpret(spec)
            self.assertEqual(result['status'], 'inapplicable', result)
            self.assertIsNone(result['derived_data'])
        self.assertEqual(derive_pointed(cyclic_sixth_root_presentation(), profile=POINTED_PROFILE)['status'], 'inapplicable')
        self.assertEqual(derive_pointed(cyclic_sixth_root_presentation(3, 2), profile=POINTED_PROFILE)['status'], 'interpreted')

    def test_gauge_unicode_zero_rows_and_representative_choice(self):
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact
        original = cyclic_sixth_root_presentation()
        expected = self.interpret(original)['derived_data']
        changed = deepcopy(original)
        u = lambda a, b: sp.I if (a, b) == ('1', '2') else sp.Integer(1)
        for key, raw in original['F'].items():
            a, b, c, d, e, f = key.split('|')
            changed['F'][key] = exact.serialize(exact.decode(raw)*u(b,c)*u(a,f)/(u(a,b)*u(e,c)))
        for key, raw in original['R'].items():
            a, b, c = key.split('|')
            changed['R'][key] = exact.serialize(exact.decode(raw)*u(b,a)/u(a,b))
        names = dict(zip(original['labels'], ['unit', 'é', 'e\u0301', 'local', 'α', 'β']))
        changed.update(labels=[names[x] for x in reversed(original['labels'])], unit=names['0'])
        changed['N'] = [[names[a], names[b], names[c], n] for a,b,c,n in changed['N']]
        changed['N'].append([names['0'], names['0'], names['1'], 0])
        for table in ('F', 'R'):
            changed[table] = {'|'.join(names[x] for x in key.split('|')): raw for key,raw in changed[table].items()}
        self.verify(changed)
        actual = self.interpret(changed)['derived_data']
        self.assertEqual(actual['local_fermion'], names[expected['local_fermion']])
        self.assertEqual(actual['labels'], changed['labels'])
        original_orbits = [frozenset(names[a] for a in pair) for pair in expected['fermion_pairs']]
        permutation = [original_orbits.index(frozenset(pair)) for pair in actual['fermion_pairs']]
        for i, old_i in enumerate(permutation):
            self.assertEqual(actual['reduced']['twist_squares'][i], expected['reduced']['twist_squares'][old_i])
            for j, old_j in enumerate(permutation):
                self.assertEqual(actual['reduced']['normalized_S'][i][j], expected['reduced']['normalized_S'][old_i][old_j])

    def test_equal_s_and_squared_twists_do_not_identify_a_phase(self):
        from itertools import product
        reduced = self.interpret(cyclic_sixth_root_presentation())['derived_data']['reduced']
        bosonic = derive_pointed(cyclic_sixth_root_presentation(3, 2), profile=POINTED_PROFILE)['derived_data']
        from autotqft.backends import exact_algebraic as exact
        self.assertEqual(reduced['normalized_S'], bosonic['normalized_S'])
        self.assertEqual(reduced['twist_squares'], [exact.serialize(exact.decode(v)**2) for v in bosonic['twists']])
        # This is not a pair of proved-distinct fermionic phases. The full
        # strict Z6 presentation splits as Z3 x sVec under label(x,e)=2*x+3*e.
        label = lambda x, e: (2*x+3*e) % 6
        self.assertEqual({label(x,e) for x,e in product(range(3),range(2))}, set(range(6)))
        for x,e,y,h in product(range(3),range(2),range(3),range(2)):
            self.assertEqual(label((x+y)%3,(e+h)%2), (label(x,e)+label(y,h))%6)
            self.assertEqual(label(x,e)*label(y,h)%6, (4*x*y+3*e*h)%6)

    def test_reduced_normalization_and_orientation_are_not_free_fit_choices(self):
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact
        spec = cyclic_sixth_root_presentation()
        data = self.interpret(spec)['derived_data']
        mirror = self.interpret(cyclic_sixth_root_presentation(k=5))['derived_data']
        field = sp.QQ.algebraic_field(sp.exp(2*sp.pi*sp.I/24))
        decode = lambda raw: field.from_sympy(exact.decode(raw))
        reduced = data['reduced']
        reps, q = reduced['representatives'], len(reduced['representatives'])
        r = lambda a, b: (field.one if '0' in (a, b) else
                         decode(spec['R'][f'{a}|{b}|{(int(a)+int(b))%6}']))
        sqrt_rank = field.from_sympy(sp.sqrt(len(spec['labels'])))
        rows = [[decode(v) for v in row] for row in reduced['normalized_S']]
        for i, a in enumerate(reps):
            full_norm = field.zero
            for j, b in enumerate(reps):
                # Our declared orientation is inverse monodromy. Restricting
                # the full degenerate S without rescaling gives norm 1/2.
                full = field.one / (r(a, b)*r(b, a)*sqrt_rank)
                full_norm += full*field.from_sympy(sp.conjugate(field.to_sympy(full)))
                self.assertEqual(rows[i][j], full*field.from_sympy(sp.sqrt(2)))
                self.assertEqual(rows[i][j]*decode(mirror['reduced']['normalized_S'][i][j]), field.one/q)
            self.assertEqual(full_norm, field.one/2)
            self.assertEqual(decode(reduced['twist_squares'][i]) *
                             decode(mirror['reduced']['twist_squares'][i]), field.one)
        self.assertNotEqual(reduced['normalized_S'], mirror['reduced']['normalized_S'])
        self.assertNotEqual(reduced['twist_squares'], mirror['reduced']['twist_squares'])
        for a, af in data['fermion_pairs']:
            self.assertEqual(r(a, a), -r(af, af))
        # The producer does not manufacture a spin-sector comparison even
        # when a caller supplies exactly matching numbers without that map.
        from autotqft.realization.comparison_program import finite_quantity_comparison
        result = finite_quantity_comparison('modular_data', self.interpret(spec), reduced, {})
        self.assertEqual(result['status'], 'prediction_unavailable')

    def test_nonresults_and_observation_failure(self):
        from autotqft.backends import exact_algebraic as exact
        spec = cyclic_sixth_root_presentation()
        expected = self.interpret(spec)
        events = []
        self.assertEqual(self.interpret(spec, progress=events.append), expected)
        self.assertEqual([event['state'] for event in events
                          if event['stage'] == 'ribbon_and_modular_data'], ['started', 'returned'])
        with patch.object(exact, 'serialize', side_effect=exact.ProductExactAlgebraicOperationalUnavailable('injected')):
            failed = self.interpret(spec)
        self.assertEqual(failed['status'], 'unresolved')
        self.assertIsNone(failed['derived_data'])
        def broken(event):
            raise OSError('observer unavailable')
        self.assertEqual(self.interpret(spec, progress=broken), expected)
        bad = cyclic_sixth_root_presentation(2)
        bad['R']['1|1|0'] = {'rat': [2, 1]}
        self.assertEqual(self.interpret(bad)['status'], 'inapplicable')
        bad['R'] = {}
        with self.assertRaises(ValueError):
            self.interpret(bad)

    def test_actual_proof_public_task_and_comparison_nonpromotion(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record as record
        from autotqft.realization import category_input, lattice_task, tqft_interpretation as owner
        from autotqft.realization.comparison_program import finite_quantity_comparison
        spec = cyclic_sixth_root_presentation()
        raw = json.dumps(spec).encode()
        proof = verify_record(raw, braided=True)
        self.assertEqual(proof.outcome, 'PROVED')
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            retained = root / 'category'; retained.mkdir()
            record.retain(proof, retained / record.FILE)
            before = {p.name: p.read_bytes() for p in retained.iterdir()}
            category = category_input.export_category_input(retained)
            result = owner.interpret_category_input(category, profile=FERMIONIC_POINTED_PROFILE)
            self.assertEqual(owner.check_supplied_interpretation(json.dumps(result).encode(), category), result)
            brief = root / 'brief.md'; brief.write_text('Inspect the scoped category data; no phase identity is supplied.')
            with patch.object(subprocess, 'Popen', side_effect=AssertionError('receiving launched a backend')):
                task = root / 'task'
                lattice_task.prepare_lattice_task(task, category_root=retained, brief=brief,
                                                  interpretation_profile=FERMIONIC_POINTED_PROFILE)
                _, inputs, _ = lattice_task.read_task(task)
                self.assertEqual(json.loads(inputs['interpretation.json']), result)
                self.assertEqual(json.loads(inputs['category.json'])['complete_presentation'], spec)
            for quantity in ('modular_data', 'closed_surface_dimension', 'tee_gamma'):
                self.assertEqual(finite_quantity_comparison(quantity, result, {}, {})['status'], 'prediction_unavailable')
            self.assertEqual(before, {p.name: p.read_bytes() for p in retained.iterdir()})
            self.assertEqual(record.reopen(retained / record.FILE).input_bytes, raw)

    def test_direct_mathematics_has_no_research_or_consumer_dependency(self):
        program = '''
import importlib.abc, json, sys
class NoHost(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('autotqft.search', 'autotqft.realization', 'autotqft.dshworker')):
            raise AssertionError(fullname)
sys.meta_path.insert(0, NoHost())
from autotqft.verification import tqft
result = tqft.derive_pointed(json.load(sys.stdin), profile=tqft.FERMIONIC_POINTED_PROFILE)
assert result['status'] == 'interpreted', result
print(json.dumps(result))
'''
        spec = cyclic_sixth_root_presentation()
        result = subprocess.run([sys.executable, '-B', '-c', program], input=json.dumps(spec),
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), self.interpret(spec))


class PointedInterpretationTest(unittest.TestCase):
    def test_mathematics_import_and_execution_need_no_research_or_consumer(self):
        probe = '''
import importlib.abc, json, sys
class CoreOnly(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'autotqft.dshworker' or fullname.startswith((
                'autotqft.search', 'autotqft.realization', 'autotqft.evidence.finite_symmetry')):
            raise AssertionError('mathematics imported a research/consumer/archive owner: ' + fullname)
sys.meta_path.insert(0, CoreOnly())
from autotqft.verification import tqft
spec = json.load(sys.stdin)
result = tqft.derive_pointed(spec, profile=tqft.POINTED_PROFILE)
assert result['status'] == 'interpreted', result
spec['indexing'] = 'multiplicity@v2'
assert tqft.derive_matrix(spec, {}, None, 1)['status'] == 'inapplicable'
print(json.dumps(result))
'''
        spec = cyclic_four_presentation()
        result = subprocess.run([sys.executable, '-B', '-c', probe], input=json.dumps(spec),
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), derive_pointed(spec, profile=POINTED_PROFILE))

    def interpret(self, spec, **kwargs):
        return derive_pointed(spec, profile=POINTED_PROFILE, **kwargs)

    def test_nonselfdual_complex_relations_and_direct_verlinde(self):
        from itertools import product
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact
        cases = (cyclic_four_presentation(), pointed_quadratic.Z3_Z3.construct(
            pointed_quadratic.Z3_Z3.build_parameter([0, 0], 1))['body']['spec'])
        for spec in cases:
            before = deepcopy(spec)
            result = self.interpret(spec)
            self.assertEqual(result['status'], 'interpreted', result)
            data = result['derived_data']
            labels, unit = spec['labels'], spec['unit']
            n = len(labels)
            field = sp.QQ.algebraic_field(sp.exp(2*sp.pi*sp.I/24))
            decode = lambda v: field.from_sympy(exact.decode(v))
            s = [[decode(v) for v in row] for row in data['normalized_S']]
            theta = list(map(decode, data['twists']))
            fusion = {(a, b): c for a, b, c, _ in spec['N']}
            # Literal quartic Verlinde contraction independently qualifies the
            # production character/orthogonality reduction; scalar decoding is shared.
            for i, j, k in product(range(n), repeat=3):
                conjugate_row = s[labels.index(data['duals'][k])]
                recovered = sum((s[i][l]*s[j][l]*conjugate_row[l]/s[labels.index(unit)][l]
                                 for l in range(n)), field.zero)
                self.assertEqual(recovered, field.one*int(fusion[labels[i], labels[j]] == labels[k]))
            for i, dual in enumerate(data['duals']):
                self.assertEqual(theta[labels.index(dual)], theta[i])
            self.assertNotEqual(data['duals'], labels)
            self.assertTrue(result['checks']['S_squared_is_charge_conjugation'])
            self.assertEqual(result['checks']['Verlinde_coefficients'], n**3)
            self.assertFalse(result['checks']['coherence_reverified'])
            self.assertEqual(data['chiral_central_charge_mod_8'], 1 if n == 4 else 0)
            self.assertEqual([r['dimension'] for r in data['closed_surface_ground_space']['examples']], [1, n, n*n])
            self.assertIsNone(data['absolute_chiral_central_charge'])
            self.assertEqual(before, spec)

    def test_c4_exact_values_distinguish_duality_from_conjugation(self):
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact
        result = self.interpret(cyclic_four_presentation())
        data = result['derived_data']
        root = {'coeffs': [1, 0, 0, 0, 1], 'root_order': 'real_imag_lex_exact@v1', 'root_index': 4}
        self.assertEqual(data['duals'], ['0', '3', '2', '1'])
        self.assertEqual(data['twists'], [{'rat': [1, 1]}, root, {'rat': [-1, 1]}, root])
        self.assertEqual(data['multiplicative_central_charge'], root)
        self.assertEqual(data['normalized_S'], [[exact.serialize((-sp.I)**(a*b)/2)
                                                for b in range(4)] for a in range(4)])
        self.assertIn('conjugate(R(a,b)R(b,a))', result['physical_scope']['framing_convention'])
        self.assertEqual(derive_pointed(cyclic_four_presentation(), profile=PROFILE)['status'], 'unsupported')
        self.assertEqual(derive_self_dual(cyclic_four_presentation(), profile=SELF_DUAL_PROFILE)['status'], 'inapplicable')

    def test_numerical_convention_preserves_all_vacuum_candidates(self):
        import numpy as np
        from autotqft.realization import observables as obs, topological_observables as topo
        from autotqft.realization.comparison_program import finite_quantity_comparison
        prediction = self.interpret(cyclic_four_presentation())
        # Explicit geometric convention control, not a physical realization.
        s = np.array([[(-1j)**(a*b)/2 for b in range(4)] for a in range(4)], dtype=np.complex128)
        t = np.diag(np.exp(1j*np.pi*np.array([0, 1, 4, 1])/4)).astype(np.complex128)
        frame = np.eye(4, dtype=np.complex128)
        action = t @ s.conj().T
        for projection in (topo.mapping_class_matrix(frame, action),
                           topo.mapping_class_overlaps(frame, action.conj().T @ action, action)):
            result = topo.modular_generator_candidates(projection, word='U*S^-1', tolerance=1e-6)
            self.assertEqual(len(result['candidates']), 4)
            self.assertIsNone(result['S'])
            self.assertIsNone(result['T'])
            vacuum = result['candidates'][0]
            np.testing.assert_allclose(obs.matrix_from_record(vacuum['S']), s, atol=1e-14)
            np.testing.assert_allclose(obs.matrix_from_record(vacuum['relative_twist']), t, atol=1e-14)
        measured = {'status': 'computed', 'request': {'kind': 'tee'}, 'result': {
            'status': 'computed', 'states': [{'state_index': 1, 'gamma_estimate_nats': math.log(2)+1e-8}]}}
        before = deepcopy(measured)
        compared = finite_quantity_comparison('tee_gamma', prediction, measured, {})
        self.assertEqual(compared['status'], 'compared')
        self.assertAlmostEqual(compared['states'][0]['difference_nats'], 1e-8, places=15)
        self.assertEqual(measured, before)

    def test_gauge_relabel_and_chiral_conjugation(self):
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact
        original = cyclic_four_presentation()
        expected = self.interpret(original)['derived_data']
        transformed = deepcopy(original)
        def u(a, b):
            return sp.I if (a, b) == ('1', '2') else sp.Integer(1)
        for key, raw in original['F'].items():
            a, b, c, d, ab, bc = key.split('|')
            transformed['F'][key] = exact.serialize(exact.decode(raw)*u(b, c)*u(a, bc)/(u(a, b)*u(ab, c)))
        for key, raw in original['R'].items():
            a, b, ab = key.split('|')
            transformed['R'][key] = exact.serialize(exact.decode(raw)*u(b, a)/u(a, b))
        actual = self.interpret(transformed)['derived_data']
        self.assertNotEqual(expected.pop('R_table'), actual.pop('R_table'))
        self.assertEqual(expected, actual)
        names = dict(zip(original['labels'], ['vacuum', 'beta', 'gamma', 'alpha']))
        transformed['labels'] = [names[a] for a in reversed(original['labels'])]
        transformed['unit'] = names[original['unit']]
        transformed['N'] = [[names[a], names[b], names[c], m] for a, b, c, m in original['N']]
        for kind in ('F', 'R'):
            transformed[kind] = {'|'.join(names[a] for a in key.split('|')):
                                 exact.serialize(sp.conjugate(exact.decode(raw)))
                                 for key, raw in transformed[kind].items()}
        actual = self.interpret(transformed)['derived_data']
        self.assertEqual(actual['vacuum_index'], 3)
        self.assertEqual(actual['duals'], ['beta', 'gamma', 'alpha', 'vacuum'])
        self.assertEqual(actual['chiral_central_charge_mod_8'], 7)
        self.assertEqual(actual['twists'][0]['root_index'], 3)

    def test_scoped_nonresults_and_exact_failure(self):
        from autotqft.backends import exact_algebraic as exact
        original = cyclic_four_presentation()
        for kind in ('F', 'R'):
            changed = deepcopy(original)
            changed[kind][next(iter(changed[kind]))] = {'rat': [2**50+1, 2**50]}
            result = self.interpret(changed)
            self.assertEqual(result['status'], 'inapplicable', result)
            self.assertIsNone(result['derived_data'])
        changed = deepcopy(original)
        for kind in ('F', 'R'):
            changed[kind] = dict.fromkeys(changed[kind], {'rat': [1, 1]})
        result = self.interpret(changed)
        self.assertEqual(result['diagnostics']['transparent_simple_objects'], original['labels'])
        self.assertIsNone(result['derived_data'])
        self.assertEqual(self.interpret(ising_presentation())['status'], 'unsupported')
        with patch.object(exact, 'serialize', side_effect=exact.ProductExactAlgebraicOperationalUnavailable('injected')):
            result = self.interpret(original)
        self.assertEqual(result['status'], 'unresolved')
        self.assertIsNone(result['derived_data'])
        original['R'].pop(next(iter(original['R'])))
        with self.assertRaises(ValueError):
            self.interpret(original)

    def test_observation_failure_and_rank_one(self):
        events = []
        spec = cyclic_four_presentation()
        expected = self.interpret(spec, progress=events.append)
        self.assertIn('ribbon_and_modular_data', [e['stage'] for e in events])
        def broken(event):
            raise OSError('diagnostic unavailable')
        self.assertEqual(self.interpret(spec, progress=broken), expected)
        spec.update(labels=['0'], N=[['0', '0', '0', 1]], F={}, R={})
        trivial = self.interpret(spec)
        self.assertEqual(trivial['status'], 'interpreted')
        self.assertEqual(trivial['derived_data']['normalized_S'], [[{'rat': [1, 1]}]])


def ising_presentation():
    """Exact transcription of the existing fixture, without evaluating text."""
    original = json.loads((Path(__file__).resolve().parents[2]/'fixtures/braided/ising.json').read_text())
    def root(coefficients, index):
        return {'coeffs':coefficients,'root_order':'real_imag_lex_exact@v1','root_index':index}
    # Order by real part, then imaginary part. The two R phases are the
    # positive-real roots -pi/8 and +3pi/8 of x^8+1, at positions 7 and 6.
    exact = {'1':{'rat':[1,1]},'-1':{'rat':[-1,1]},
             'sqrt(2)/2':root([-1,0,2],2),'-sqrt(2)/2':root([-1,0,2],1),
             '-I':root([1,0,1],1),
             'exp(-I*pi/8)':root([1,0,0,0,0,0,0,0,1],7),
             'exp(3*I*pi/8)':root([1,0,0,0,0,0,0,0,1],6)}
    return {'schema':'spec@v3','indexing':'scalar@v1','ring':'fixture','cat':'no_name_dispatch',
            'labels':original['basis_labels'],'unit':original['unit_label'],
            'N':[[row[k] for k in ('a','b','c','n')] for row in original['fusion_coefficients']],
            'F':{key:deepcopy(exact[value]) for key,value in original['f_symbols'].items()},
            'R':{key:deepcopy(exact[value]) for key,value in original['r_symbols'].items()},
            'unrecognised':[],'multiplicity_free':True}


def fibonacci_presentation():
    """Transcribe the existing fixture, including its mixed-conjugate F root."""
    original = json.loads((Path(__file__).resolve().parents[2]/'fixtures/braided/fibonacci.json').read_text())
    def root(coefficients, index):
        return {'coeffs':coefficients,'root_order':'real_imag_lex_exact@v1','root_index':index}
    exact = {'1':{'rat':[1,1]}, '1/GoldenRatio':root([-1,1,1],2),
             '-1/GoldenRatio':root([-1,-1,1],1),
             '1/sqrt(GoldenRatio)':root([-1,0,1,0,1],4),
             'exp(-4*I*pi/5)':root([1,1,1,1,1],1),
             'exp(3*I*pi/5)':root([1,-1,1,-1,1],2)}
    return {'schema':'spec@v3','indexing':'scalar@v1','ring':'fixture','cat':'no_name_dispatch',
            'labels':original['basis_labels'],'unit':original['unit_label'],
            'N':[[row[k] for k in ('a','b','c','n')] for row in original['fusion_coefficients']],
            'F':{key:deepcopy(exact[value]) for key,value in original['f_symbols'].items()},
            'R':{key:deepcopy(exact[value]) for key,value in original['r_symbols'].items()},
            'unrecognised':[],'multiplicity_free':True}


def negative_indicator_presentation():
    """The co-reviewed A1 level-two coordinates in the fixture's fusion labels.

    This is an exact test transcription, not a category constructor. Its
    complete coherence is checked separately from physical interpretation.
    """
    spec = ising_presentation()
    spec['F']['sigma|sigma|sigma|sigma|1|1']['root_index'] = 1
    spec['F']['sigma|sigma|sigma|sigma|psi|psi']['root_index'] = 2
    for key in ('sigma|sigma|psi|psi|1|sigma', 'sigma|psi|psi|sigma|sigma|1',
                'psi|sigma|sigma|psi|sigma|1', 'psi|psi|sigma|sigma|1|sigma'):
        spec['F'][key] = {'rat': [-1, 1]}
    for key, index in (('sigma|sigma|1', 4), ('sigma|sigma|psi', 8),
                       ('sigma|psi|sigma', 2), ('psi|sigma|sigma', 2)):
        spec['R'][key]['root_index'] = index
    return spec


class UnitarySelfDualInterpretationTest(unittest.TestCase):
    def interpret(self, spec, **kwargs):
        return derive_self_dual(spec, profile=UNITARY_SELF_DUAL_PROFILE, **kwargs)

    def test_negative_indicator_is_retained_without_widening_positive_cup_scope(self):
        spec = negative_indicator_presentation()
        before = deepcopy(spec)
        old = derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(old['status'], 'inapplicable')
        self.assertIsNone(old['derived_data'])
        result = self.interpret(spec)
        self.assertEqual(result['status'], 'interpreted', result)
        data = result['derived_data']
        positive = derive_self_dual(ising_presentation(), profile=SELF_DUAL_PROFILE)['derived_data']
        for key in ('quantum_dimensions', 'total_quantum_dimension', 'normalized_S',
                    'closed_surface_ground_space', 'topological_entanglement_entropy'):
            self.assertEqual(data[key], positive[key])
        self.assertEqual(data['frobenius_schur_indicators'], [1, -1, 1])
        self.assertEqual(data['twists'][1]['root_index'], 6)
        self.assertEqual(data['chiral_central_charge_mod_8'], {'rat': [3, 2]})
        self.assertNotEqual(data['twists'], positive['twists'])
        self.assertIsNone(data['absolute_chiral_central_charge'])
        self.assertFalse(result['checks']['coherence_reverified'])
        self.assertEqual(spec, before)
        self.assertEqual(derive_self_dual(spec, profile=SELF_DUAL_PROFILE), old)

    def test_positive_overlap_and_distinct_modular_indicator_identity(self):
        from itertools import product
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact

        for spec in (ising_presentation(), fibonacci_presentation()):
            old = derive_self_dual(spec, profile=SELF_DUAL_PROFILE)['derived_data']
            new = self.interpret(spec)['derived_data']
            self.assertEqual(new.pop('frobenius_schur_indicators'), [1]*len(spec['labels']))
            self.assertEqual(new, old)
        semions = pointed_quadratic.V4.construct(
            pointed_quadratic.V4.build_parameter([1, 3], 0))['body']['spec']
        # Ng--Schauenburg's second-indicator identity is different from the
        # production vacuum-entry derivation. Scalar decoding is shared.
        field = sp.QQ.algebraic_field(sp.exp(sp.I*sp.pi/8))
        decode = lambda value: field.from_sympy(exact.decode(value))
        for spec in (negative_indicator_presentation(), ising_presentation(), semions):
            data = self.interpret(spec)['derived_data']
            labels = spec['labels']
            dimensions = dict(zip(labels, map(decode, data['quantum_dimensions'])))
            twists = dict(zip(labels, map(decode, data['twists'])))
            total = decode(data['total_quantum_dimension'])
            n = {(a,b,c): m for a,b,c,m in spec['N']}
            for a, indicator in zip(labels, data['frobenius_schur_indicators']):
                recovered = sum((n.get((b,c,a), 0)*dimensions[b]*dimensions[c]*
                                 (twists[b]/twists[c])**2 for b,c in product(labels, repeat=2)),
                                field.zero)/(total*total)
                self.assertEqual(recovered, indicator*field.one)

    def test_label_order_and_chirality_are_not_inferred_from_names(self):
        original = negative_indicator_presentation()
        names = {'1': 'vacuum', 'sigma': 'a', 'psi': 'b'}
        changed = deepcopy(original)
        changed.update(labels=['b', 'vacuum', 'a'], unit='vacuum', ring='misleading', cat='misleading')
        changed['N'] = [[names[a], names[b], names[c], m] for a,b,c,m in original['N']]
        for kind in ('F', 'R'):
            changed[kind] = {'|'.join(names[a] for a in key.split('|')): deepcopy(value)
                             for key, value in original[kind].items()}
        for value in changed['R'].values():
            if 'root_index' in value:
                value['root_index'] += 1 if value['root_index'] % 2 else -1
        data = self.interpret(changed)['derived_data']
        self.assertEqual(data['vacuum_index'], 1)
        self.assertEqual(data['frobenius_schur_indicators'], [1, 1, -1])
        self.assertEqual(data['chiral_central_charge_mod_8'], {'rat': [13, 2]})
        self.assertEqual(data['twists'][2]['root_index'], 5)

    def test_unitary_vertex_gauge_preserves_indicator_and_metric_scope(self):
        import sympy as sp
        from autotqft.backends import exact_algebraic as exact

        original = negative_indicator_presentation()
        expected = self.interpret(original)['derived_data']
        for factor, status in ((sp.I, 'interpreted'), (sp.Integer(2), 'inapplicable')):
            changed = deepcopy(original)
            def u(a, b, c):
                return factor if (a,b,c) == ('sigma','sigma','1') else sp.Integer(1)
            for key, raw in original['F'].items():
                a,b,c,d,e,f = key.split('|')
                coefficient = u(b,c,f)*u(a,f,d)/(u(a,b,e)*u(e,c,d))
                changed['F'][key] = exact.serialize(exact.decode(raw)*coefficient)
            self.assertEqual(changed['F']['sigma|sigma|sigma|sigma|1|1'],
                             original['F']['sigma|sigma|sigma|sigma|1|1'])
            # This diagonal vertex change leaves every R coordinate intact.
            result = self.interpret(changed)
            self.assertEqual(result['status'], status, result)
            if status == 'interpreted':
                self.assertEqual(result['derived_data'], expected)
            else:
                self.assertIsNone(result['derived_data'])
                self.assertIn('not unitary', result['reason'])

    def test_invalid_or_unresolved_extra_structure_never_gets_predictions(self):
        from autotqft.backends import exact_algebraic as exact

        original = negative_indicator_presentation()
        changed = deepcopy(original)
        changed['F']['sigma|sigma|sigma|sigma|1|1']['root_index'] = 2
        near = deepcopy(original)
        near['R']['psi|psi|1'] = {'rat': [-(2**50+1), 2**50]}
        transparent = presentation('0010')
        transparent['R'] = {key: {'rat': [1, 1]} for key in transparent['R']}
        for spec in (changed, near, transparent):
            result = self.interpret(spec)
            self.assertEqual(result['status'], 'inapplicable', result)
            self.assertIsNone(result['derived_data'])
        with patch.object(exact, 'serialize', side_effect=exact.ProductExactAlgebraicOperationalUnavailable('injected')):
            result = self.interpret(original)
        self.assertEqual(result['status'], 'unresolved')
        self.assertIsNone(result['derived_data'])
        result = derive_self_dual(original, profile='unknown-profile')
        self.assertEqual(result['status'], 'unsupported')
        self.assertIsNone(result['derived_data'])


class SelfDualInterpretationTest(unittest.TestCase):
    def test_mixed_conjugates_preserve_exact_physical_predictions(self):
        spec=fibonacci_presentation()
        before=deepcopy(spec)
        result=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'interpreted',result)
        data=result['derived_data']
        root=lambda coefficients,index: {'coeffs':coefficients,'root_order':'real_imag_lex_exact@v1','root_index':index}
        self.assertEqual(data['quantum_dimensions'],[{'rat':[1,1]},root([-1,-1,1],2)])
        self.assertEqual(data['total_quantum_dimension'],root([5,0,-5,0,1],4))
        self.assertEqual(data['twists'],[{'rat':[1,1]},root([1,1,1,1,1],2)])
        self.assertEqual(data['chiral_central_charge_mod_8'],{'rat':[14,5]})
        self.assertIsNone(data['absolute_chiral_central_charge'])
        self.assertEqual([x['dimension'] for x in data['closed_surface_ground_space']['examples']],[1,2,5,15])
        self.assertFalse(result['checks']['coherence_reverified'])
        self.assertEqual(spec,before)
        # The same polynomial with an imaginary root is a different input.
        spec['F']['tau|tau|tau|tau|1|tau']['root_index']=2
        changed=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(changed['status'],'inapplicable',changed)
        self.assertIsNone(changed['derived_data'])

    def test_shared_scalar_failure_does_not_become_a_physical_verdict(self):
        from autotqft.backends import exact_algebraic
        events=[]
        with patch.object(exact_algebraic, 'serialize',
                          side_effect=exact_algebraic.ProductExactAlgebraicOperationalUnavailable('injected exact failure')):
            result=derive_self_dual(ising_presentation(),progress=events.append, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'unresolved')
        self.assertIsNone(result['derived_data'])
        self.assertEqual([(x['state'],x['scalar']) for x in events if x['stage']=='encode_scalar'],
                         [('started',1),('failed',1)])

    def test_nonpointed_fixture_derives_complete_positive_predictions(self):
        spec = ising_presentation()
        before = deepcopy(spec)
        result = derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'interpreted',result)
        self.assertEqual(result['profile'],SELF_DUAL_PROFILE)
        data=result['derived_data']
        root=lambda coefficients,index: {'coeffs':coefficients,'root_order':'real_imag_lex_exact@v1','root_index':index}
        one,zero,half={'rat':[1,1]},{'rat':[0,1]},{'rat':[1,2]}
        positive,negative=root([-1,0,2],2),root([-1,0,2],1)
        self.assertEqual(data['quantum_dimensions'],[one,root([-2,0,1],2),one])
        self.assertEqual(data['total_quantum_dimension'],{'rat':[2,1]})
        self.assertEqual(data['normalized_S'],[[half,positive,half],[positive,zero,negative],[half,negative,half]])
        twist=root([1,0,0,0,0,0,0,0,1],8)
        self.assertEqual(data['twists'],[one,twist,{'rat':[-1,1]}])
        self.assertEqual(data['multiplicative_central_charge'],twist)
        self.assertEqual(data['chiral_central_charge_mod_8'],{'rat':[1,2]})
        self.assertIsNone(data['absolute_chiral_central_charge'])
        self.assertEqual([r['dimension'] for r in data['closed_surface_ground_space']['examples']],[1,3,10,36])
        self.assertEqual(data['closed_surface_ground_space']['finite_lattice_exact_degeneracy'],'not_implied')
        self.assertEqual(data['topological_entanglement_entropy']['gamma_nats'],{'log_base':'e','argument':{'rat':[2,1]}})
        self.assertEqual(result['checks']['stored_F_coordinates'],14)
        self.assertEqual(result['checks']['stored_R_isometries'],5)
        self.assertFalse(result['checks']['coherence_reverified'])
        self.assertEqual(spec,before)
        from autotqft.realization.comparison_program import finite_quantity_comparison
        measurement = {'status':'computed','request':{'kind':'tee'},'result':{
            'status':'computed','states':[{'state_index':1,'gamma_estimate_nats':math.log(2)}]}}
        compared = finite_quantity_comparison('tee_gamma', result, measurement, {})
        self.assertEqual(compared['status'],'compared')
        self.assertEqual(compared['states'][0]['difference_nats'],0.)
        self.assertNotIn('within_stated_numerical_allowance', compared['states'][0])

    def test_label_permutation_and_chiral_conjugation(self):
        original=ising_presentation()
        names={'1':'vacuum','sigma':'a','psi':'b'}
        changed=deepcopy(original)
        changed['labels']=['b','vacuum','a']
        changed['unit']='vacuum'
        changed['ring']=changed['cat']='misleading_pointed_name'
        changed['N']=[[names[a],names[b],names[c],n] for a,b,c,n in original['N']]
        for kind in ('F','R'):
            changed[kind]={'|'.join(names[a] for a in key.split('|')):deepcopy(value)
                           for key,value in original[kind].items()}
        for value in changed['R'].values():
            if 'root_index' in value:
                i=value['root_index'];value['root_index']=i+1 if i%2 else i-1
        result=derive_self_dual(changed, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'interpreted',result)
        data=result['derived_data']
        self.assertEqual(data['vacuum_index'],1)
        self.assertEqual(data['labels'],changed['labels'])
        self.assertEqual(data['chiral_central_charge_mod_8'],{'rat':[15,2]})
        self.assertEqual(data['twists'][2]['root_index'],7)

    def test_pointed_overlap_and_observer_failure(self):
        spec=presentation('0010')
        events=[]
        result=derive_self_dual(spec,progress=events.append, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'interpreted',result)
        old=derive_pointed(spec, profile=PROFILE)['derived_data']
        data=result['derived_data']
        self.assertEqual(data['twists'],[{'rat':[x,1]} for x in old['twists']])
        self.assertEqual(data['normalized_S'],[[{'rat':x['rational']} for x in row] for row in old['normalized_S']])
        completed=[e for e in events if e['stage']=='unitary_F_blocks' and e['state']=='progress']
        self.assertEqual([e['completed'] for e in completed],list(range(1,4**4+1)))
        self.assertEqual(completed[-1]['total'],4**4)
        def broken_observer(event):
            raise OSError('observation failed')
        self.assertEqual(derive_self_dual(spec,progress=broken_observer, profile=SELF_DUAL_PROFILE),result)

    def test_explicit_zero_fusion_rows_do_not_request_nonexistent_R(self):
        spec=presentation('0010')
        before=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        spec['N'].append([spec['unit'],spec['unit'],spec['labels'][1],0])
        self.assertEqual(derive_self_dual(spec, profile=SELF_DUAL_PROFILE),before)

    def test_changed_metric_and_near_unit_R_are_not_rounded_into_success(self):
        spec=ising_presentation()
        spec['F']['sigma|sigma|sigma|sigma|1|1']={'coeffs':[-2,0,1],'root_order':'real_imag_lex_exact@v1','root_index':2}
        result=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIn('not unitary',result['reason'])
        spec=presentation('0010')
        spec['R'][next(iter(spec['R']))]={'rat':[2**50+1,2**50]}
        result=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIn('not unitary',result['reason'])

    def test_other_valid_cup_conventions_and_degenerate_braiding_keep_nonpredictions(self):
        spec=pointed_quadratic.V4.construct(pointed_quadratic.V4.build_parameter([1,3],0))['body']['spec']
        self.assertEqual(derive_pointed(spec,profile=FOURTH_ROOT_PROFILE)['status'],'interpreted')
        result=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIn('positive-cup',result['reason'])
        self.assertIsNone(result['derived_data'])
        spec=presentation('0010')
        spec['R']={k:{'rat':[1,1]} for k in spec['R']}
        result=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['diagnostics']['transparent_simple_objects'],spec['labels'])
        self.assertIsNone(result['derived_data'])

    def test_changed_scalar_and_incomplete_data_stay_explicit(self):
        spec=presentation('0010')
        # This irreducible polynomial has real and imaginary roots; choosing
        # its positive real root must not reuse an all-real ordering assumption.
        spec['F'][next(iter(spec['F']))]={'coeffs':[-1,0,1,0,1],'root_order':'real_imag_lex_exact@v1','root_index':4}
        result=derive_self_dual(spec, profile=SELF_DUAL_PROFILE)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIsNone(result['derived_data'])
        spec=presentation('0010')
        spec['F'].pop(next(iter(spec['F'])))
        with self.assertRaises(ValueError):
            derive_self_dual(spec, profile=SELF_DUAL_PROFILE)


class MatrixInterpretationTest(unittest.TestCase):
    def test_native_diagnostics_and_progress_are_not_exact_coordinates(self):
        from autotqft.backends import julia_process as backend
        category, witness = self.inputs()
        native = {'outcome': 'UNRESOLVED', 'reason': 'native diagnostic e\u0301',
                  'data': {'elapsed_seconds': 0.125}}
        event = {'phase': 'test_progress', 'elapsed_seconds': 0.125, 'detail': 'e\u0301'}
        def capture(*args, **kwargs):
            kwargs['observe_stderr_line'](json.dumps(event).encode())
            return subprocess.CompletedProcess([], 0, json.dumps(native).encode(), b'')
        events = []
        with patch.object(backend, 'configured_julia_command', return_value=['not-executed']), \
                patch.object(backend, 'capture_process', side_effect=capture):
            result = interpret_category_input(category, profile=MATRIX_PROFILE, witness=witness,
                                              seconds=1, progress=events.append)
        self.assertEqual(result['status'], 'unresolved', result)
        self.assertEqual(result['reason'], native['reason'])
        self.assertEqual(result['diagnostics']['witness_result'], native['data'])
        self.assertIsNone(result['derived_data'])
        self.assertEqual(events, [event])

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'), 'native runtime not configured')
    def test_native_unicode_description_and_distinct_labels_reach_retained_readback(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record as record
        from autotqft.realization import category_input, tqft_interpretation as owner

        scalar = cyclic_four_presentation()
        names = dict(zip(scalar['labels'], ['é', 'e\u0301', '\u4e8c', '😀']))
        scalar.update(cat='cafe\u0301', labels=list(names.values()), unit=names[scalar['unit']])
        scalar['N'] = [[names[a], names[b], names[c], m] for a,b,c,m in scalar['N']]
        for table in ('F', 'R'):
            scalar[table] = {'|'.join(names[x] for x in key.split('|')): value
                             for key,value in scalar[table].items()}
        expected = derive_pointed(scalar, profile=POINTED_PROFILE)['derived_data']
        category, witness = self.inputs(scalar)
        raw = json.dumps(category['complete_presentation'], ensure_ascii=False, indent=2).encode() + b'\n'
        proof = verify_record(raw, braided=True, deadline=time.monotonic() + 90)
        self.assertEqual(proof.outcome, 'PROVED', proof.body['checks'])
        witness['complete_presentation_reference'] = record.input_reference(proof)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / record.FILE
            record.retain(proof, path)
            original = path.read_bytes()
            exported = category_input.export_category_input(directory)
            result = owner.interpret_retained_category(directory, profile=MATRIX_PROFILE,
                                                       witness=witness, seconds=90)
            self.assertEqual(result['status'], 'interpreted', result)
            for key in ('labels', 'unit', 'duals', 'normalized_S', 'twists'):
                self.assertEqual(result['derived_data'][key], expected[key], key)
            self.assertEqual(result['supplied_witness'], witness)
            self.assertEqual(owner.check_supplied_interpretation(json.dumps(result).encode(), exported), result)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(record.reopen(path).input_bytes, raw)
        # Ordinary JSON transport does not certify approximate witness entries.
        witness['complete_presentation_reference'] = category['construction_context']['subject']
        witness['twists'][scalar['unit']] = {'rat': [1.0, 1]}
        bad = interpret_category_input(category, profile=MATRIX_PROFILE, witness=witness, seconds=90)
        self.assertEqual(bad['status'], 'inapplicable', bad)
        self.assertEqual(bad['diagnostics']['native_outcome'], 'INPUT_INVALID')
        self.assertIsNone(bad['derived_data'])

    def test_task_owns_exact_witness_intake_and_preserves_unavailable_research(self):
        from autotqft.evidence import exact_json
        from autotqft.realization import category_input, lattice_task, tqft_interpretation as owner
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record

        # Exercise the real complete-proof reader and task resources. Only the
        # optional interpreter's nonresults are controlled; this is not a new
        # matrix-interpretation or supplied-witness validity qualification.
        spec = presentation('0010')
        spec_raw = exact_json.canonical_bytes(spec)
        execution = verify_record(spec_raw, braided=True)
        self.assertEqual(execution.outcome, 'PROVED')
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            category_root = root/'category'
            category_root.mkdir()
            category_record.retain(execution, category_root / category_record.FILE)
            category, _ = category_input.read_category_input(category_root)
            original = {p.name: p.read_bytes() for p in category_root.iterdir()}
            _, witness = self.inputs(spec)
            witness['complete_presentation_reference'] = category['construction_context']['subject']
            witness['gram']['0|0|0'] = [[{'rat': [2**80 + 1, 1]}]]
            witness['research_note'] = {'text': 'e\u0301', 'elapsed_seconds': 0.125}
            brief = root/'brief.md'; brief.write_text('Research the complete category without inferring extra structure.')
            path = root/'witness.json'; raw = json.dumps(witness).encode(); path.write_bytes(raw)
            for status in ('inapplicable', 'unsupported', 'unresolved'):
                answer = {'profile': MATRIX_PROFILE, 'status': status, 'derived_data': None}
                with self.subTest(status=status), \
                        patch.object(subprocess, 'Popen', side_effect=AssertionError('task recomputed category')), \
                        patch.object(owner, 'interpret_category_input', return_value=answer) as produce:
                    task = root/status
                    lattice_task.prepare_lattice_task(task, category_root=category_root, brief=brief,
                        interpretation_profile=MATRIX_PROFILE, interpretation_witness=path,
                        interpretation_seconds=7, allow_uninterpreted=True)
                    produce.assert_called_once()
                    self.assertEqual(produce.call_args.args, (category,))
                    self.assertEqual(produce.call_args.kwargs['witness'], witness)
                    self.assertEqual(produce.call_args.kwargs['seconds'], 7)
                    _, inputs, _ = lattice_task.read_task(task)
                    self.assertEqual(json.loads(inputs['category.json']), category)
                    self.assertEqual(json.loads(inputs['interpretation.json']), answer)
                    self.assertEqual(inputs['interpretation-witness.json'], raw)
                    self.assertEqual(inputs['retained-complete_presentation.json'], spec_raw)
                    self.assertEqual(inputs['retained-verification_record.json'], execution.raw)
            self.assertEqual({p.name: p.read_bytes() for p in category_root.iterdir()}, original)
            with patch.object(lattice_task, 'read_category_input') as read:
                for kwargs in ({'interpretation_witness': raw}, {'interpretation_seconds': 2},
                        {'interpretation': raw, 'interpretation_profile': MATRIX_PROFILE},
                        {'interpretation_profile': POINTED_PROFILE, 'interpretation_witness': raw}):
                    with self.assertRaises(ValueError):
                        lattice_task.prepare_lattice_task(root/'invalid', category_root=root/'category', brief=brief, **kwargs)
                read.assert_not_called()

    def inputs(self, spec=None):
        spec = deepcopy(spec if spec is not None else cyclic_four_presentation())
        if spec['indexing'] == 'scalar@v1':
            spec['indexing'] = 'multiplicity@v2'
            for table, suffix in (('F', '|1|1|1|1'), ('R', '|1|1')):
                spec[table] = {key+suffix: value for key,value in spec[table].items()}
        category = {'complete_presentation': spec,
            'presentation_summary': {'completeness': 'complete_N_F_R'},
            'retained_result_reference': 'test-original-proof-reference',
            'construction_context': {'subject': 'test-original-spec-reference'}}
        witness = {'complete_presentation_reference': category['construction_context']['subject'],
            'gram': {'|'.join((a,b,c)): [[{'rat': [int(i==j),1]} for j in range(m)]
                                      for i in range(m)] for a,b,c,m in spec['N'] if m},
            'twists': {a: ({'rat': [1,1]} if a==spec['unit'] else
                          spec['R'].get(f'{a}|{a}|{next(c for x,b,c,m in spec["N"] if (x,b)==(a,a) and m)}|1|1', {'rat':[1,1]}))
                       for a in spec['labels']}}
        return category, witness

    def test_binding_budget_and_scoped_native_failures(self):
        from autotqft.backends import julia_process as backend
        category, witness = self.inputs()
        before = deepcopy((category,witness))
        def run(witness=witness, **kwargs):
            return interpret_category_input(category, profile=MATRIX_PROFILE, witness=witness,
                                            seconds=kwargs.pop('seconds',5), **kwargs)
        with patch.object(backend, 'configured_julia_command', return_value=['native-test']), \
                patch.object(backend, 'capture_process') as call:
            for changed in (None, {**witness,'complete_presentation_reference':'different-gauge'}):
                self.assertEqual(run(changed)['status'],'inapplicable')
            call.assert_not_called()
            for seconds in (None, True, -1, 0, math.inf, math.nan):
                with self.assertRaises(ValueError): run(seconds=seconds)
            for outcome, status in (('INPUT_INVALID','inapplicable'), ('INPUT_INCOMPLETE','inapplicable'),
                    ('DISPROVED','inapplicable'), ('DEGENERATE','inapplicable'),
                    ('UNSUPPORTED','unsupported'), ('UNRESOLVED','unresolved')):
                call.return_value = subprocess.CompletedProcess([], 0, json.dumps({
                    'outcome':outcome,'reason':'selected-witness-control','data':{}}).encode(), b'')
                result=run()
                self.assertEqual(result['status'],status)
                self.assertEqual(result['diagnostics']['native_outcome'],outcome)
                self.assertIsNone(result['derived_data'])
                self.assertEqual(result['complete_presentation_reference'], witness['complete_presentation_reference'])
            for code, raw in ((1,b''),(0,b'incomplete json'),(0,b'{"outcome":"unexpected"}')):
                call.return_value=subprocess.CompletedProcess([],code,raw,b'native dependency unavailable')
                result=run()
                self.assertEqual(result['status'],'unresolved')
                if code:
                    self.assertEqual(result['diagnostics']['stderr_tail'],'native dependency unavailable')
            for error in (OSError('native unavailable'), TimeoutError('stalled'),
                          backend.ExactBackendProcessConfigurationError('missing runtime')):
                call.side_effect=error
                self.assertEqual(run()['status'],'unresolved')
        self.assertEqual((category,witness),before)
        from autotqft.realization import tqft_interpretation as owner
        self.assertNotIn(MATRIX_PROFILE,MATH.PROFILES)  # No unusable automatic CLI choice.
        category['presentation_summary']['completeness']='complete_N_F'
        with patch.object(backend,'capture_process') as call:
            self.assertEqual(run()['status'],'unsupported')
            call.assert_not_called()
        category['presentation_summary']['completeness']='complete_N_F_R'
        with patch.object(owner,'export_category_input',return_value=category) as read, \
                patch.object(MATH,'derive_matrix',return_value={'status':'unresolved'}) as derive:
            result=owner.interpret_retained_category('original-root',profile=MATRIX_PROFILE,witness=witness,seconds=5)
            read.assert_called_once_with('original-root')
            derive.assert_called_once_with(category['complete_presentation'],
                                          category['construction_context']['subject'],witness,5,None)
            self.assertEqual(result['complete_presentation_reference'],witness['complete_presentation_reference'])

    def test_real_native_deadline_and_staging_cleanup(self):
        from autotqft.backends import julia_process as backend
        category, witness = self.inputs()
        paths=[]; deadlines=[]
        def command(environment, driver, spec, witness, *, repo, deadline):
            paths.extend([spec,witness]); deadlines.append(deadline)
            self.assertEqual(json.loads(spec.read_text()),category['complete_presentation'])
            return [sys.executable,'-c','import time; time.sleep(5)']
        began=time.monotonic()
        with patch.object(backend,'configured_julia_command',side_effect=command):
            result=interpret_category_input(category,profile=MATRIX_PROFILE,witness=witness,seconds=0.15)
        self.assertEqual(result['status'],'unresolved', result)
        self.assertIn('wall budget',result['reason'])
        self.assertLess(time.monotonic()-began,2)
        self.assertLessEqual(deadlines[0],began+0.2)
        self.assertTrue(all(not p.exists() for p in paths))

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'), 'native runtime not configured')
    def test_native_nonselfdual_and_genuine_multiplicity(self):
        scalar=cyclic_four_presentation()
        expected=derive_pointed(scalar,profile=POINTED_PROFILE)['derived_data']
        category,witness=self.inputs(scalar)
        # Explicit zeros must not change any support or scientific conclusion.
        category['complete_presentation']['N'].append(['0','0','1',0])
        events=[]
        result=interpret_category_input(category,profile=MATRIX_PROFILE,witness=witness,seconds=90,progress=events.append)
        self.assertEqual(result['status'],'interpreted',result)
        for key in ('normalized_S','twists','duals','quantum_dimensions','total_quantum_dimension',
                    'topological_T','multiplicative_central_charge','chiral_central_charge_mod_8'):
            self.assertEqual(result['derived_data'][key],expected[key],key)
        self.assertEqual(result['supplied_witness'],witness)
        from autotqft.realization.tqft_interpretation import check_supplied_interpretation
        self.assertEqual(check_supplied_interpretation(json.dumps(result).encode(),category),result)
        self.assertEqual(sum(e.get('phase')=='UNITARY_METRIC_POSITIVITY' and e.get('state')=='STARTED' for e in events),1)
        self.assertTrue(any(e.get('phase')=='UNITARY_MODULAR_VERLINDE' and e.get('completed')==64 for e in events))
        # These are prequalified mathematical inputs, not fabricated retained proofs.
        spec=json.loads((Path(__file__).resolve().parents[2]/'fixtures/mult_control_a4.spec.json').read_text())
        category,witness=self.inputs(spec)
        dims={'1':1,'1p':1,'1pp':1,'3':3}
        for key,rows in witness['gram'].items():
            a,b,c=key.split('|')
            scale=1 if spec['unit'] in (a,b) else dims[c]
            for i,row in enumerate(rows): row[i]={'rat':[scale,1]}
        witness['twists']=dict.fromkeys(spec['labels'],{'rat':[1,1]})
        result=interpret_category_input(category,profile=MATRIX_PROFILE,witness=witness,seconds=90)
        self.assertEqual(result['status'],'inapplicable',result)
        self.assertEqual(result['diagnostics']['native_outcome'],'DEGENERATE')
        self.assertEqual(result['diagnostics']['witness_result']['transparent_simple_objects'],spec['labels'])
        from autotqft.verification.category_test import field_a4
        category['complete_presentation'] = field_a4()[1]
        field_result=interpret_category_input(category,profile=MATRIX_PROFILE,witness=witness,seconds=90)
        self.assertEqual(field_result['status'],'inapplicable',field_result)
        self.assertEqual(field_result['diagnostics']['native_outcome'],'DEGENERATE')
        self.assertEqual(field_result['diagnostics']['witness_result'],result['diagnostics']['witness_result'])
        del witness['twists'][spec['labels'][-1]]
        missing=interpret_category_input(category,profile=MATRIX_PROFILE,witness=witness,seconds=90)
        self.assertEqual(missing['status'],'inapplicable',missing)
        self.assertEqual(missing['diagnostics']['native_outcome'],'INPUT_INVALID')
        self.assertIsNone(missing['derived_data'])


class GeneralInterpretationTest(unittest.TestCase):
    def retain(self, spec):
        from autotqft.evidence import category_record
        from autotqft.verification.category_test import check
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)/'category'
        root.mkdir()
        proof = check(spec)
        self.assertEqual(proof.outcome, 'PROVED')
        category_record.retain(proof, root/category_record.FILE)
        return root

    def test_only_a_complete_proved_unitary_branch_supplies_physical_predictions(self):
        from autotqft.verification import qualification
        for name, subject in [('bosonic_modular', 'bosonic_unitary_modular'),
                              ('fermionic_anyon', 'fermionic_super_modular')]:
            other = 'fermionic_anyon' if name == 'bosonic_modular' else 'bosonic_modular'
            data = {'normalized_S': [[1]], 'checks': {'S_unitarity': True, 'positive_dimensions': True}}
            if name == 'fermionic_anyon':
                data = {'labels':['1','f'], 'local_fermion':'f', 'spin_TQFT':'not_selected',
                        'fermion_pairs':[['1','f']], 'reduced': {**data, 'twist_squares': [1],
                            'representatives':['1'], 'vacuum_index':0}}
            else:
                data.update(labels=['1'], twists=[1], T_convention='diag(twists)',
                            closed_surface_dimensions=[{'rat':[1,1]}, {'rat':[1,1]}])
            data.update(unit='1', transparent_simple_objects=data['labels'])
            branch = {'status':'PROVED', 'unitary': True, 'subject':'given_braiding', 'data':data}
            report = {'status':'evaluated', 'scope':'fixed_NF_and_given_braiding',
                      'unitarizable':{'value':True}, 'checks':{'ribbon':{'outcome':'PROVED'},
                          'pseudo_unitary':True, 'transparent_simple_objects':data['labels'],
                          'fermion_orbits':{'outcome':'PROVED'}},
                      'interpretations': {name:branch, other:{'status':'DISPROVED'},
                                          'state_sum':{'status':'PROVED','unitary':True}}}
            self.assertEqual(qualification.direct_interpretation(report)['type'], subject)
            for key in ('checks', 'unitarizable'):
                incomplete = deepcopy(report)
                del incomplete[key]
                self.assertEqual(qualification.direct_interpretation(incomplete)['status'], 'unresolved')
            for matrix in ([[1, 0]], [[1], [0]], [1], None):
                candidate = deepcopy(report)
                block = candidate['interpretations'][name]['data']
                block.get('reduced', block)['normalized_S'] = matrix
                self.assertEqual(qualification.direct_interpretation(candidate)['status'], 'unresolved')
            for change, expected in (({'unitary':None}, 'unresolved'), ({'unitary':False}, 'inapplicable'),
                                     ({'status':'UNRESOLVED'}, 'unresolved'), ({'data':{}}, 'unresolved'),
                                     ({'status':'DISPROVED'}, 'inapplicable')):
                candidate = deepcopy(report)
                candidate['interpretations'][name].update(change)
                choice = qualification.direct_interpretation(candidate)
                self.assertEqual(choice['status'], expected)
                self.assertNotIn('type', choice)
            self.assertEqual(qualification.direct_interpretation({**report, 'scope':'fixed_NF'})['status'],
                             'unsupported')

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                         'native runtime not configured')
    def test_general_fermionic_profile_reaches_lattice_and_orbit_comparison(self):
        from autotqft.completion.quantum_group import generate_a1
        from autotqft.completion.subcategory import restrict_spec
        from autotqft.realization import lattice_task
        from autotqft.realization.comparison_program import (
            fermion_orbit_comparison, finite_quantity_comparison, selected_quantity_comparison)
        from autotqft.realization.tqft_qualification import prediction_index
        spec = restrict_spec(generate_a1(6), ['0','2','4','6'])
        root = self.retain(spec)
        brief = root.parent/'brief.md'
        brief.write_text('Use the intrinsic data of the given braiding.')
        task = root.parent/'lattice'
        from autotqft.evidence import category
        from autotqft.verification import qualification
        with patch.object(qualification, 'qualify', wraps=qualification.qualify) as qualify, \
                patch.object(category, 'read', wraps=category.read) as reader:
            lattice_task.prepare_lattice_task(task, category_root=root, brief=brief, qualify=True,
                                              interpretation_profile=MATH.GENERAL_PROFILE)
            self.assertEqual(qualify.call_count, 1)
            self.assertEqual(reader.call_count, 1)
        manifest, files, _ = lattice_task.read_task(task)
        kinds = {entry['name']:entry['kind'] for entry in manifest['files']}
        result = json.loads(files['interpretation.json'])
        report = json.loads(files['qualification.json'])
        self.assertEqual(report['checks'], result['checks'])
        self.assertEqual(MATH.direct_observables(report)['derived_data'], result['derived_data'])
        self.assertEqual(result['physical_scope']['type'], 'fermionic_super_modular')
        self.assertIn('Antiperiodic', result['physical_scope']['modular_spin_structure'])
        view = prediction_index(kinds, files)['interpretation.json']
        self.assertEqual(view['reduced_path'], ['derived_data','reduced'])
        self.assertEqual(view['observables']['chiral_central_charge']['meaning'], 'congruence_mod_half')
        data = result['derived_data']
        self.assertEqual(data['local_fermion'], '6')
        self.assertNotIn('closed_surface_ground_space', data)
        self.assertNotIn('chiral_central_charge_mod_8', data)
        self.assertEqual(data['spin_TQFT'], 'not_selected')
        reduced = data['reduced']
        self.assertNotIn('topological_T', reduced)
        self.assertEqual(reduced['topological_T_squared'],
                         [[{'rat':[1,1]}, {'rat':[0,1]}],[{'rat':[0,1]}, {'rat':[-1,1]}]])
        comparison = fermion_orbit_comparison(result, twist_squares=[1.,-1.],
            correspondence={'representatives':['6','4'], 'basis':'Both fermion partners',
                            'twist_squares':{'direction':'forward',
                                             'physical_interpretation':'Vacuum-relative double twist'}})
        self.assertEqual(comparison['quantities']['twist_squares']['max_entry_discrepancy'], 0.)
        surface = {'sector':'11', 'parity':'total', 'physical_interpretation':'Periodic along both cycles.'}
        model = {'instance':{'shape':[2,2], 'periodic':[True,True]}}
        single_sector = {'prefixes':[], 'sector':{'scoped_dimension':2, 'physical_full_dimension':4}}
        estimate = finite_quantity_comparison('closed_surface_dimension', result, single_sector,
                                              model, spin_surface=surface)
        self.assertEqual(estimate['predicted_dimension'], 2)
        self.assertFalse(estimate['global_sector_ordering_available'])
        self.assertEqual(estimate['hypothesis_analysis']['status'], 'global_sector_ordering_unavailable')
        legacy = {**result, 'derived_data':dict(data)}
        legacy['derived_data'].pop('torus_ground_space')
        legacy['derived_data'].pop('chiral_central_charge_mod_half')
        for prediction, parity in ((legacy,'total'), (result,'odd')):
            estimate = finite_quantity_comparison('closed_surface_dimension', prediction, {}, model,
                                                  spin_surface={**surface, 'parity':parity})
            self.assertEqual(estimate['status'], 'prediction_unavailable')
        cc = {'meaning':'congruence_mod_half', 'orientation':'forward',
              'physical_interpretation':'Chiral central charge with the chosen orientation.'}
        value = selected_quantity_comparison('chiral_central_charge', result, 2.25, correspondence=cc)
        self.assertEqual(value['comparison_period'], 0.5)
        self.assertEqual(value['max_entry_discrepancy'], 0.)
        for prediction, meaning in ((legacy,'congruence_mod_half'), (result,'congruence_mod_8')):
            value = selected_quantity_comparison('chiral_central_charge', prediction, 2.25,
                                                 correspondence={**cc, 'meaning':meaning})
            self.assertEqual(value['status'], 'prediction_unavailable')

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                         'native runtime not configured')
    def test_bosonic_general_profile_checks_nonorthonormal_gauge_without_supplied_twists(self):
        from autotqft.evidence import tqft
        from autotqft.realization.category_input import export_category_input
        from autotqft.verification.properties_test import identity_gram
        # Change just the sigma,sigma -> 1 basis by a factor of two.
        spec = ising_presentation()
        def scale(a,b,c):
            return 2 if (a,b,c) == ('sigma','sigma','1') else 1
        for key, value in spec['F'].items():
            a,b,c,d,e,f = key.split('|')
            factor = Fraction(scale(a,b,e)*scale(e,c,d), scale(b,c,f)*scale(a,f,d))
            if factor != 1:
                if 'rat' in value:
                    new = Fraction(*value['rat'])*factor
                    value['rat'] = [new.numerator, new.denominator]
                else:
                    square = factor**2/2
                    value['coeffs'] = [-square.numerator,0,square.denominator]
        spec['labels'] = ['psi','sigma','1']
        root = self.retain(spec)
        category = export_category_input(root)
        gram = identity_gram(spec)
        gram['sigma|sigma|1'] = [[{'rat':[1,4]}]]
        witness = {'gram':gram, 'complete_presentation_reference':category['construction_context']['subject']}
        with self.assertRaises(ValueError):
            interpret_category_input(category, profile=MATH.GENERAL_PROFILE,
                                     witness={**witness, 'complete_presentation_reference':'other'})
        result = interpret_category_input(category, profile=MATH.GENERAL_PROFILE, witness=witness)
        self.assertEqual(result['status'], 'interpreted', result.get('reason'))
        self.assertEqual(result['physical_scope']['type'], 'bosonic_unitary_modular')
        self.assertEqual(result['checks']['supplied_metric']['outcome'], 'PROVED')
        data = result['derived_data']
        self.assertEqual(data['vacuum_index'], 2)
        self.assertEqual([v['dimension'] for v in data['closed_surface_ground_space']['examples']], [1,3,10,36])
        self.assertEqual([r[i] for i,r in enumerate(data['topological_T'])], data['twists'])
        self.assertEqual(data['twists'][0], {'rat':[-1,1]})
        automatic = tqft.interpret(root)
        self.assertEqual(automatic['physical_scope'], result['physical_scope'])
        self.assertEqual(automatic['complete_presentation_reference'], result['complete_presentation_reference'])
        self.assertEqual(automatic['checks']['identity_metric']['outcome'], 'DISPROVED')
        self.assertEqual(automatic['checks']['diagonal_metric']['outcome'], 'PROVED')
        self.assertEqual(automatic['derived_data'], data)


class ExplicitInterpretationScopeTest(unittest.TestCase):
    def test_scope_is_required_before_reading_or_interpreting_input(self):
        from autotqft.realization import tqft_interpretation as owner

        with patch.object(owner, 'export_category_input') as read:
            for operation in (derive_pointed, derive_self_dual,
                              owner.interpret_category_input, owner.interpret_retained_category):
                with self.subTest(operation=operation.__name__):
                    with self.assertRaisesRegex(TypeError, 'profile'):
                        operation(None)
            read.assert_not_called()

    def test_explicit_scope_and_optional_task_interpretation_preserve_the_parent(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record
        from autotqft.verification.category_test import c2
        from autotqft.realization import category_input, lattice_task, tqft_interpretation as owner

        spec = c2()
        spec['F']['x|x|x|x|1|1'] = {'rat': [-1, 1]}
        spec['R']['x|x|1'] = phase(1)
        raw = json.dumps(spec).encode()
        proof = verify_record(raw, braided=True)
        self.assertEqual(proof.outcome, 'PROVED')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            retained = root / 'category'
            retained.mkdir()
            category_record.retain(proof, retained / category_record.FILE)
            before = {p.name: p.read_bytes() for p in retained.iterdir()}
            category = category_input.export_category_input(retained)
            narrow = owner.interpret_category_input(category, profile=PROFILE)
            selected = owner.interpret_category_input(category, profile=POINTED_PROFILE)
            self.assertEqual(narrow['status'], 'unsupported')
            self.assertIsNone(narrow['derived_data'])
            self.assertEqual(selected['status'], 'interpreted')
            self.assertEqual(selected['complete_presentation_reference'],
                             narrow['complete_presentation_reference'])
            self.assertEqual(owner.interpret_retained_category(retained, profile=POINTED_PROFILE), selected)
            supplied = json.dumps(selected).encode()
            brief = root / 'brief.txt'
            brief.write_text('Inspect the category without assuming a physical realization.')
            with patch.object(owner, 'interpret_category_input',
                              side_effect=AssertionError('No implicit interpretation or recomputation')):
                lattice_task.prepare_lattice_task(root / 'bare', category_root=retained, brief=brief)
                _, bare, _ = lattice_task.read_task(root / 'bare')
                self.assertNotIn('interpretation.json', bare)
                lattice_task.prepare_lattice_task(root / 'supplied', category_root=retained,
                                                 brief=brief, interpretation=supplied)
                _, reused, _ = lattice_task.read_task(root / 'supplied')
                self.assertEqual(reused['interpretation.json'], supplied)
            self.assertEqual({p.name: p.read_bytes() for p in retained.iterdir()}, before)
            self.assertEqual(category_record.reopen(retained / category_record.FILE).input_bytes, raw)


class TQFTInterpretationTest(unittest.TestCase):
    def test_unicode_category_and_finite_metadata_survive_complete_receiving(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record as record, construction
        from autotqft.verification.category_test import c2
        from autotqft.realization import category_input, lattice_task, tqft_interpretation as owner

        spec = c2()
        spec['F']['x|x|x|x|1|1'] = {'rat': [-1, 1]}
        spec['R']['x|x|1'] = phase(1)
        names = {'1': 'é', 'x': 'e\u0301'}
        spec.update(labels=list(names.values()), unit=names['1'], cat='cafe\u0301')
        spec['N'] = [[names[a], names[b], names[c], m] for a,b,c,m in spec['N']]
        for table in ('F', 'R'):
            spec[table] = {'|'.join(names[x] for x in key.split('|')): value
                           for key,value in spec[table].items()}
        raw = json.dumps(spec, ensure_ascii=False, indent=2).encode() + b'\n'
        proof = verify_record(raw, braided=True)
        self.assertEqual(proof.outcome, 'PROVED', proof.body['checks'])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            retained = root / 'category'
            retained.mkdir()
            record.retain(proof, retained / record.FILE)
            information = {'notes': {'é': 1, 'e\u0301': 2}, 'elapsed_seconds': 0.125}
            construction.retain(retained, record.input_reference(proof), information)
            before = {p.name: p.read_bytes() for p in retained.iterdir()}
            category = category_input.export_category_input(retained)
            result = owner.interpret_category_input(category, profile=POINTED_PROFILE)
            self.assertEqual(result['status'], 'interpreted', result)
            self.assertEqual(result['derived_data']['labels'], spec['labels'])
            result['diagnostics'] = {'elapsed_seconds': 0.125, 'note': 'e\u0301'}
            encoded = json.dumps(result).encode()
            self.assertEqual(owner.check_supplied_interpretation(encoded, category), result)
            brief = root / 'brief.md'
            brief.write_text('Inspect supplied category data without inferring physical realization.')
            with patch.object(subprocess, 'Popen', side_effect=AssertionError('receiving recomputed mathematics')):
                task = root / 'task'
                lattice_task.prepare_lattice_task(task, category_root=retained, brief=brief, interpretation=encoded)
                _, inputs, _ = lattice_task.read_task(task)
                self.assertEqual(inputs['interpretation.json'], encoded)
                self.assertEqual(json.loads(inputs['category.json']), category)
                self.assertEqual(json.loads(inputs['retained-construction.json'])['information'], information)
            self.assertEqual({p.name: p.read_bytes() for p in retained.iterdir()}, before)
            self.assertEqual(record.reopen(retained / record.FILE).input_bytes, raw)
            altered = deepcopy(result)
            altered['derived_data']['twists'][0] = 1.0
            with self.assertRaises(ValueError):
                owner.check_supplied_interpretation(json.dumps(altered).encode(), category)
            altered = dict(result, complete_presentation_reference={})
            with self.assertRaises(ValueError):
                owner.check_supplied_interpretation(json.dumps(altered).encode(), category)
            with self.assertRaises(ValueError):
                owner.check_supplied_interpretation(b'{"status":"interpreted","status":"unresolved"}', category)

    def test_explicit_trivial_multiplicity_indices_preserve_physical_predictions(self):
        from autotqft.evidence.category_contract import validate_complete_spec_v3
        from autotqft.realization.tqft_interpretation import interpret_category_input
        cases = [(presentation('0010'), POINTED_PROFILE), (cyclic_four_presentation(), POINTED_PROFILE),
                 (fibonacci_presentation(), UNITARY_SELF_DUAL_PROFILE),
                 (ising_presentation(), UNITARY_SELF_DUAL_PROFILE)]
        for spec, profile in cases:
            with self.subTest(profile=profile, labels=spec['labels']):
                # This exercises the pure interpretation of an already checked
                # coordinate view; it does not manufacture a proof receipt.
                category = {'complete_presentation': spec,
                    'presentation_summary': {'completeness': 'complete_N_F_R'},
                    'retained_result_reference': 'original-retained-reference',
                    'construction_context': {'subject': 'original-complete-matrix-reference'}}
                expected = interpret_category_input(category, profile=profile)
                matrix = deepcopy(spec)
                matrix['indexing'] = 'multiplicity@v2'
                for table, suffix in (('F', '|1|1|1|1'), ('R', '|1|1')):
                    matrix[table] = {key+suffix: value for key, value in matrix[table].items()}
                validate_complete_spec_v3(matrix, braided=True)
                category['complete_presentation'] = matrix
                before = deepcopy(category)
                measured = interpret_category_input(category, profile=profile)
                self.assertIn('original coefficients', measured.pop('coordinate_view'))
                self.assertEqual(measured, expected)
                self.assertEqual(category, before)
                self.assertEqual(measured['complete_presentation_reference'], 'original-complete-matrix-reference')
                # Genuine multiplicity must never be truncated to a scalar
                # view; the retained evidence owner handles validity separately.
                matrix['multiplicity_free'] = False
                matrix['N'][-1][-1] = 2
                unsupported = interpret_category_input(category, profile=profile)
                self.assertEqual(unsupported['status'], 'unsupported')
                self.assertIsNone(unsupported['derived_data'])
                self.assertNotIn('coordinate_view', unsupported)

    def test_all_eight_supported_points_keep_distinct_twist_information(self):
        counts = {0: 0, 4: 0}
        for parameter in pointed_bicharacter.all_parameters():
            result = derive_pointed(pointed_bicharacter.construct(parameter)["body"]["spec"], profile=PROFILE)
            self.assertEqual(result["status"], "interpreted")
            data = result["derived_data"]
            matrix = parameter["body"]["matrix"]
            # Independent character evaluation from the constructor's explicit
            # F2 coordinates, rather than deriving twists from the stored R table.
            expected_twists = [(-1)**sum(((a >> i) & 1)*matrix[i][j]*((a >> j) & 1)
                                        for i in range(2) for j in range(2)) for a in range(4)]
            self.assertEqual(data["twists"], expected_twists)
            self.assertEqual(data["total_quantum_dimension"], 2)
            self.assertEqual(data["transparent_simple_objects"], [data["unit"]])
            self.assertIsNone(data["absolute_chiral_central_charge"])
            self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"],
                             {"log_base": "e", "argument": 2})
            counts[data["chiral_central_charge_mod_8"]] += 1
        self.assertEqual(counts, {0: 6, 4: 2})

    def test_toric_and_three_fermion_data_are_not_interchangeable(self):
        toric = derive_pointed(presentation("0010"), profile=PROFILE)["derived_data"]
        chiral = derive_pointed(presentation("1011"), profile=PROFILE)["derived_data"]
        self.assertEqual(toric["twists"], [1, 1, 1, -1])
        self.assertEqual(chiral["twists"], [1, -1, -1, -1])
        self.assertEqual(len(toric["lagrangian_subgroups_in_this_profile"]), 2)
        self.assertEqual(chiral["lagrangian_subgroups_in_this_profile"], [])
        self.assertEqual(toric["closed_surface_ground_space"], chiral["closed_surface_ground_space"])
        self.assertEqual(toric["normalized_S"], chiral["normalized_S"])
        expected_s = [[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]]
        actual_s = [[Fraction(*x["rational"]) for x in row] for row in toric["normalized_S"]]
        self.assertEqual(actual_s, [[Fraction(x, 2) for x in row] for row in expected_s])

    def test_labels_and_unit_position_do_not_choose_the_interpretation(self):
        original = presentation("0010")
        old_labels = original["labels"]
        names = dict(zip(old_labels, ["vac", "alpha", "beta", "gamma"]))
        changed = deepcopy(original)
        order = [3, 0, 2, 1]
        changed["labels"] = [names[old_labels[i]] for i in order]
        changed["unit"] = names[original["unit"]]
        changed["N"] = [[names[a], names[b], names[c], n] for a, b, c, n in original["N"]]
        for kind in ("F", "R"):
            changed[kind] = {"|".join(names[x] for x in key.split("|")): value
                             for key, value in original[kind].items()}
        data = derive_pointed(changed, profile=PROFILE)["derived_data"]
        self.assertEqual(data["vacuum_index"], 1)
        self.assertEqual(data["twists"], [-1, 1, 1, 1])
        self.assertEqual(data["labels"], changed["labels"])

    def test_transparent_and_non_bicharacter_inputs_do_not_get_modular_predictions(self):
        trivial = presentation("0010")
        trivial["R"] = {k: {"rat": [1, 1]} for k in trivial["R"]}
        result = derive_pointed(trivial, profile=PROFILE)
        self.assertEqual(result["status"], "inapplicable")
        self.assertEqual(result["diagnostics"]["transparent_simple_objects"], trivial["labels"])
        self.assertIsNone(result["derived_data"])
        broken = presentation("0010")
        key = next(iter(broken["R"]))
        broken["R"][key] = {"rat": [-broken["R"][key]["rat"][0], 1]}
        result = derive_pointed(broken, profile=PROFILE)
        self.assertEqual(result["status"], "inapplicable")
        self.assertIn("bicharacter", result["reason"])

    def test_nontrivial_associator_remains_outside_the_selected_profile(self):
        parameter = pointed_quadratic.V4.build_parameter([1, 3], 1)
        spec = pointed_quadratic.V4.construct(parameter)["body"]["spec"]
        result = derive_pointed(spec, profile=PROFILE)
        self.assertEqual(result["status"], "unsupported")
        self.assertIsNone(result["derived_data"])
        self.assertIn("F=1", result["reason"])

    def test_fourth_root_profile_against_quadratic_form_on_all_32_parameters(self):
        counts = {"interpreted": 0, "inapplicable": 0}
        coordinates = ((0, 0), (1, 0), (0, 1), (1, 1))
        for parameter in pointed_quadratic.V4.all_parameters():
            spec = pointed_quadratic.V4.construct(parameter)["body"]["spec"]
            result = derive_pointed(spec, profile=FOURTH_ROOT_PROFILE)
            counts[result["status"]] += 1
            p, q = parameter["body"]["p_parameters"], parameter["body"]["q01_parameter"]
            # Evaluate the quadratic form and its polar pairing in the public
            # F2 coordinates, independently of the presented R table.
            monodromy = [[(-1)**(p[0]*x[0]*y[0] + p[1]*x[1]*y[1] +
                                      q*(x[0]*y[1]+x[1]*y[0])) for y in coordinates]
                         for x in coordinates]
            transparent = [spec["labels"][i] for i, row in enumerate(monodromy) if row == [1]*4]
            with self.subTest(p=p, q=q):
                if len(transparent) > 1:
                    self.assertEqual(result["status"], "inapplicable")
                    self.assertEqual(result["diagnostics"]["transparent_simple_objects"], transparent)
                    self.assertIsNone(result["derived_data"])
                    continue
                data = result["derived_data"]
                self.assertEqual(data["twists"], [interpreted_phase(
                    p[0]*x[0]+p[1]*x[1]+2*q*x[0]*x[1]) for x in coordinates])
                self.assertEqual(data["normalized_S"], [[{"rational": [v, 2]} for v in row]
                                                       for row in monodromy])
                self.assertIsNone(data["absolute_chiral_central_charge"])
                self.assertEqual(data["closed_surface_ground_space"]["finite_lattice_exact_degeneracy"],
                                 "not_implied")
        self.assertEqual(counts, {"interpreted": 16, "inapplicable": 16})

    def test_semion_products_and_conjugation_keep_chiral_information(self):
        for p, expected in (([1, 3], 0), ([1, 1], 2), ([3, 3], 6)):
            spec = pointed_quadratic.V4.construct(pointed_quadratic.V4.build_parameter(p, 0))["body"]["spec"]
            data = derive_pointed(spec, profile=FOURTH_ROOT_PROFILE)["derived_data"]
            self.assertEqual(data["chiral_central_charge_mod_8"], expected)
            self.assertEqual(data["multiplicative_central_charge"], interpreted_phase(expected//2))
            self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"],
                             {"log_base": "e", "argument": 2})

    def test_unitary_gauge_change_preserves_predictions_but_not_the_R_table(self):
        spec = pointed_quadratic.V4.construct(
            pointed_quadratic.V4.build_parameter([1, 3], 0))["body"]["spec"]
        labels = spec["labels"]
        index = {a: i for i, a in enumerate(labels)}
        cochain = {(a, b): (index[a]+2*index[b]) % 4 if a != labels[0] and b != labels[0] else 0
                   for a in labels for b in labels}
        exponent = lambda value: next(k for k in range(4) if phase(k) == value)
        changed = deepcopy(spec)
        # This is the stored F-basis convention. The public exact category
        # verifier accepts it; reversing only the R cochain sign fails the
        # hexagons. The interpreter itself does not reverify coherence.
        for key, value in spec["F"].items():
            a, b, c, _, ab, bc = key.split("|")
            changed["F"][key] = phase(exponent(value) + cochain[b, c] + cochain[a, bc]
                                     - cochain[a, b] - cochain[ab, c])
        for key, value in spec["R"].items():
            a, b, _ = key.split("|")
            changed["R"][key] = phase(exponent(value) + cochain[b, a] - cochain[a, b])
        before = derive_pointed(spec, profile=FOURTH_ROOT_PROFILE)["derived_data"]
        after = derive_pointed(changed, profile=FOURTH_ROOT_PROFILE)["derived_data"]
        self.assertNotEqual(before.pop("R_table"), after.pop("R_table"))
        self.assertEqual(before, after)
        self.assertTrue(any(v in (phase(1), phase(3)) for v in changed["F"].values()))

    def test_unqualified_coefficient_gauges_do_not_get_rounded_into_unitarity(self):
        original = pointed_quadratic.V4.construct(
            pointed_quadratic.V4.build_parameter([1, 3], 0))["body"]["spec"]
        for kind, value in (("F", {"rat": [2, 1]}), ("R", {"rat": [1, 2]}),
                            ("R", {"coeffs": [1, 0, 0, 0, 1],
                                   "root_order": "real_imag_lex_exact@v1", "root_index": 4})):
            spec = deepcopy(original)
            spec[kind][next(iter(spec[kind]))] = value
            result = derive_pointed(spec, profile=FOURTH_ROOT_PROFILE)
            self.assertEqual(result["status"], "unsupported")
            self.assertIsNone(result["derived_data"])

    def test_general_genus_prediction_has_no_finite_lattice_exactness_claim(self):
        for genus, expected in ((0, 1), (1, 4), (2, 16), (5, 1024)):
            self.assertEqual(pointed_v4_genus_dimension(genus), expected)
        for invalid in (-1, True, 1.0, "1"):
            with self.assertRaises(ValueError):
                pointed_v4_genus_dimension(invalid)
        data = derive_pointed(presentation("0010"), profile=PROFILE)["derived_data"]
        self.assertEqual(data["closed_surface_ground_space"]["finite_lattice_exact_degeneracy"], "not_implied")


if __name__ == "__main__":
    unittest.main()
