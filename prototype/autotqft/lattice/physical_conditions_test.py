"""Exact physical-scope and transport controls without a numerical framework."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from autotqft.lattice import interpret, load
from autotqft.lattice.expressions import DefinitionError
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.lattice.physical_conditions import describe_conditions, resolve_charges

ROOT = Path(__file__).resolve().parents[3]


def square(shape=(2, 2), *, fermion=False):
    return {'format':'lattice-model@v2', 'id':'withheld-candidate',
        'units':{'energy':'E0','length':'a'},
        'lattice':{'vectors':[[1,0],[0,1]],'basis':[{'id':'s','position':[0,0]}]},
        'local_spaces':{'q':{'basis':{'states':[0,1]},'parity':[1,-1] if fermion else [1,1],
            'operators':{'n':{'matrix':[[0,0],[0,1]]},'c':{'matrix':[[0,1],[0,0]]},
                         'cd':{'matrix':[[0,0],[1,0]]},
                         'z':{'matrix':[[{'rational':[1,2]},0],[0,{'rational':[-1,2]}]]}}}},
        'assignment':{'s':'q'},
        'domains':{'sites':{'members':['a'],'patterns':[{'id':'site','members':{'a':{'basis':'s','offset':[0,0]}}}]},
                   'bonds':{'members':['a','b'],'patterns':[
                       {'id':name,'members':{'a':{'basis':'s','offset':[0,0]},'b':{'basis':'s','offset':offset}}}
                       for name,offset in [('x',[1,0]),('y',[0,1])]]}},
        'terms':[{'id':'onsite','domain':'sites','coefficient':-4,'operators':[['q','n','a']]},
                 {'id':'hop','domain':'bonds','coefficient':-1,'operators':[['q','cd','a'],['q','c','b']],'hc':True}],
        'instance':{'shape':list(shape),'periodic':[True,True]}}


def number(value, *, modulus=1):
    return {'charges':[{'sum':{'q':'n'},'value':value,'modulus':modulus}]}


def pair_conditions(value=1, *, operator='n', modulus=1):
    return {'charges': [{'domain': 'bonds',
        'sum': [['q', operator, 'a'], ['q', operator, 'b']],
        'value': value, 'modulus': modulus}]}


def selected_states(model, resolved):
    if resolved is None:
        return list(model.full_basis())
    states=[]
    for state in model.full_basis():
        values=[sum(row[local][j] for local,row in zip(state,resolved['charges']))
                for j in range(len(resolved['target']))]
        if all((value == target if mod == 1 else (value-target) % mod == 0)
               for value,target,mod in zip(values,resolved['target'],resolved['moduli'])):
            states.append(state)
    return states


class LocalPhysicalConditions(unittest.TestCase):
    def test_repeated_pair_conditions_are_not_a_global_sum(self):
        for rows in (2, 3):
            for fermion in (False, True):
                with self.subTest(rows=rows, fermion=fermion):
                    source = square((2, rows), fermion=fermion)
                    source['domains']['bonds']['patterns'] = source['domains']['bonds']['patterns'][:1]
                    packet = prepare_numerical_study(source, pair_conditions())
                    model = interpret(packet['model'])
                    resolved = resolve_charges(model, packet['physical_conditions'])
                    expected = [s for s in model.full_basis()
                                if all(s[2*y]+s[2*y+1] == 1 for y in range(rows))]
                    self.assertEqual(selected_states(model, resolved), expected)
                    self.assertEqual(len(expected), 2**rows)
                    original = interpret(source)
                    global_states = selected_states(original, resolve_charges(original, number(rows)))
                    self.assertGreater(len(global_states), len(expected))
                    self.assertEqual(resolved['target'], [1]*(2*rows))
                    # Cold sorted JSON cannot change geometry or condition bindings.
                    cold = json.loads(json.dumps(packet, sort_keys=True))
                    self.assertEqual(prepare_numerical_study(cold['model'], cold['physical_conditions']), cold)
                    self.assertEqual(resolve_charges(original, pair_conditions()), resolved)
                    for state in original.full_basis():
                        self.assertEqual(original.column(state), model.column(state))

    def test_overlapping_and_redundant_conditions_keep_the_intersection(self):
        source = square(); source['terms'] = []
        model = interpret(source)
        conditions = pair_conditions()
        # On a 2x2 torus, opposite occupations on every x/y bond leave
        # just the two checkerboards, not all six half-filled configurations.
        expected = [(0, 1, 1, 0), (1, 0, 0, 1)]
        self.assertEqual(selected_states(model, resolve_charges(model, conditions)), expected)
        conditions['charges'] += deepcopy(conditions['charges']) + number(2)['charges']
        self.assertEqual(selected_states(model, resolve_charges(model, conditions)), expected)
        self.assertEqual(selected_states(model, resolve_charges(model, pair_conditions(0, operator='z'))), expected)
        self.assertEqual(selected_states(model, resolve_charges(model, pair_conditions(1, modulus=2))), expected)

    def test_boundary_occurrences_and_alias_multiplicity_are_explicit(self):
        source = square((1, 2)); source['terms'] = []
        source['domains']['bonds']['patterns'] = source['domains']['bonds']['patterns'][:1]
        model = interpret(source)
        self.assertEqual(selected_states(model, resolve_charges(model, pair_conditions(2))), [(1, 1)])
        self.assertEqual(selected_states(model, resolve_charges(model, pair_conditions(1))), [])
        source['instance']['shape'] = [2, 2]
        source['instance']['periodic'] = [False, False]
        model = interpret(source)
        self.assertEqual(len(selected_states(model, resolve_charges(model, pair_conditions()))), 4)
        self.assertIn('2 retained equations, 2 omitted', describe_conditions(model, pair_conditions()))
        source['domains']['bonds']['outside'] = 'error'
        with self.assertRaisesRegex(DefinitionError, 'outside open geometry'):
            prepare_numerical_study(source, pair_conditions())

    def test_nonuniform_targets_and_explicit_records_survive_neutral_transport(self):
        for records in (False, True):
            with self.subTest(records=records):
                source = square(); source['terms'] = []
                if records:
                    source['domains']['bonds'] = {'members': ['a', 'b'], 'records': [
                        {'id': f'pair-{y}', 'members': {
                            'a': {'basis': 's', 'cell': [0, y]},
                            'b': {'basis': 's', 'cell': [1, y]}},
                         'values': {'private-target': y}} for y in range(2)]}
                    conditions = pair_conditions({'value': 'private-target'})
                else:
                    source['domains']['bonds']['patterns'] = source['domains']['bonds']['patterns'][:1]
                    source['domains']['bonds']['anchors'] = [[0, 0], [0, 1]]
                    conditions = pair_conditions({'anchor': 1})
                packet = prepare_numerical_study(source, conditions)
                self.assertNotIn('private-target', json.dumps(packet))
                model = interpret(packet['model'])
                resolved = resolve_charges(model, packet['physical_conditions'])
                self.assertEqual(resolved['target'], [0, 1])
                self.assertEqual(selected_states(model, resolved), [(0, 0, 0, 1), (0, 0, 1, 0)])
                self.assertEqual(prepare_numerical_study(packet['model'], packet['physical_conditions']), packet)

    def test_empty_domain_is_vacuous_but_still_checks_declaration(self):
        source = square(); source['domains']['bonds']['anchors'] = []
        model = interpret(source)
        self.assertIsNone(resolve_charges(model, pair_conditions()))
        self.assertIn('0 retained equations', describe_conditions(model, pair_conditions()))
        self.assertEqual(len(selected_states(model, resolve_charges(model, pair_conditions()))), 16)
        with self.assertRaisesRegex(DefinitionError, 'scalar'):
            prepare_numerical_study(source, pair_conditions({'equal': [1, 1]}))

    def test_fields_and_member_positions_bind_targets_on_the_same_domain(self):
        source = square(); source['terms'] = []
        source['domains']['bonds']['patterns'] = source['domains']['bonds']['patterns'][:1]
        source['fields'] = {'private-offset': {'kind': 'pattern', 'domain': 'bonds'}}
        source['instance']['fields'] = {'private-offset': [{'key': 'x', 'value': 0}]}
        conditions = pair_conditions({'add': [
            {'field': ['private-offset']}, {'position': ['a', 1, 'representative']}]})
        packet = prepare_numerical_study(source, conditions)
        self.assertNotIn('private-offset', json.dumps(packet))
        model = interpret(packet['model'])
        self.assertEqual(selected_states(model, resolve_charges(model, packet['physical_conditions'])),
                         [(0, 0, 0, 1), (0, 0, 1, 0)])
        source['fields']['private-offset']['domain'] = 'sites'
        source['instance']['fields']['private-offset'] = [{'key': 'site', 'value': 0}]
        with self.assertRaisesRegex(DefinitionError, 'different domain'):
            prepare_numerical_study(source, conditions)

    def test_domain_references_and_member_spaces_are_not_guessed(self):
        source = square()
        invalid = [pair_conditions(operator='c'), pair_conditions(operator='missing')]
        for field, value in [('domain', None), ('domain', 'absent'), ('sum', []),
                             ('sum', {'q': 'n'}), ('sum', [['q', 'n', 'absent']]),
                             ('sum', [['absent', 'n', 'a']])]:
            item = pair_conditions(); item['charges'][0][field] = value; invalid.append(item)
        for conditions in invalid:
            with self.subTest(conditions=conditions), self.assertRaises(DefinitionError):
                prepare_numerical_study(source, conditions)
        source['local_spaces']['other'] = deepcopy(source['local_spaces']['q'])
        # A second basis site makes both spaces assigned, but the member still
        # refers to the first space. A name alone cannot change that binding.
        source['lattice']['basis'].append({'id': 't', 'position': [0, {'rational': [1, 2]}]})
        source['assignment'] = {'s': 'q', 't': 'other'}
        conditions = pair_conditions(); conditions['charges'][0]['sum'][0][0] = 'other'
        with self.assertRaisesRegex(DefinitionError, 'assigned factor space'):
            prepare_numerical_study(source, conditions)


class PhysicalConditions(unittest.TestCase):
    def test_two_dimensional_spin_scope_and_zero_winding(self):
        conditions={'charges':[{'sum':{'q':'z'},'value':{'multiply':[
            {'rational':[-1,6]},{'extent':0},{'extent':1}]}}]}
        # With Sz=1/2-n this is two-thirds occupation, not one-third.
        occupations=number({'multiply':[{'rational':[2,3]},{'extent':0},{'extent':1}]})
        identity={'unitary':[[1,0],[0,1]]}
        for shape,target,count in [((3,3),-3,84),((3,4),-4,495),((4,3),-4,495)]:
            with self.subTest(shape=shape):
                source=square(shape);source['boundary']={'q':[identity,identity]}
                packet=prepare_numerical_study(source,conditions)
                model=interpret(packet['model']);resolved=resolve_charges(model,packet['physical_conditions'])
                self.assertEqual(resolved['target'],[target])
                self.assertEqual(resolved['charges'][0],[[1],[-1]])
                selected=selected_states(model,resolved)
                self.assertEqual(len(selected),count)
                self.assertEqual(selected,selected_states(interpret(source),resolve_charges(interpret(source),occupations)))
                self.assertEqual(prepare_numerical_study(packet['model'],packet['physical_conditions']),packet)
        source['instance']['shape']=[4,4]
        with self.assertRaisesRegex(DefinitionError,'do not round'):
            prepare_numerical_study(source,conditions)

    def test_joint_transport_preserves_exact_actions_and_renames_conditions(self):
        for fermion in [False,True]:
            source=square(fermion=fermion)
            source['instance']['parameters']={'private-density':{'rational':[1,2]}}
            conditions=number({'multiply':[{'parameter':'private-density'},{'extent':0},{'extent':1}]})
            original=deepcopy((source,conditions));packet=prepare_numerical_study(source,conditions)
            self.assertEqual((source,conditions),original)
            self.assertNotIn('private-density',json.dumps(packet))
            self.assertNotIn('withheld-candidate',json.dumps(packet))
            before,after=interpret(source),interpret(packet['model'])
            self.assertEqual(resolve_charges(before,conditions),resolve_charges(after,packet['physical_conditions']))
            for state in before.full_basis():
                self.assertEqual(before.column(state),after.column(state))

    def test_no_restriction_fixed_zero_and_parity_are_distinct(self):
        model=interpret(square(fermion=True))
        self.assertIsNone(resolve_charges(model,{'charges':[]}))
        self.assertEqual(len(selected_states(model,resolve_charges(model,number(0)))),1)
        self.assertEqual(len(selected_states(model,resolve_charges(model,number(0,modulus=2)))),8)
        self.assertEqual(len(selected_states(model,resolve_charges(model,number(-1,modulus=2)))),8)
        self.assertIn('physical restrictions',describe_conditions(model,number(2)))

    def test_cell_filling_is_not_site_filling(self):
        source=load(ROOT/'harness/contracts/examples/lattice-v2/binary-cell.json')
        conditions={'charges':[{'sum':{'Q':'n'},'value':{'multiply':[{'rational':[1,3]},{'extent':0}]}}]}
        for cells,particles in [(3,1),(6,2)]:
            source['instance']['shape']=[cells,1]
            packet=prepare_numerical_study(source,conditions);model=interpret(packet['model'])
            self.assertEqual(len(model.assignment),2*cells)
            self.assertEqual(resolve_charges(model,packet['physical_conditions'])['target'],[particles])
        source['instance']['shape']=[4,1]
        with self.assertRaisesRegex(DefinitionError,'do not round'):
            prepare_numerical_study(source,conditions)

    def test_component_numbers_and_truncated_boson_charge(self):
        source=square((1,1));source['terms']=[]
        source['local_spaces']['q']={'basis':{'states':[0,1,2,3]},'parity':[1,-1,-1,1],
            'operators':{'nu':{'matrix':np.diag([0,1,0,1]).tolist()},
                         'nd':{'matrix':np.diag([0,0,1,1]).tolist()}}}
        conditions={'charges':[{'sum':{'q':name},'value':value} for name,value in [('nu',1),('nd',0)]]}
        model=interpret(source)
        self.assertEqual(selected_states(model,resolve_charges(model,conditions)),[(1,)])
        source['local_spaces']['q']={'basis':{'states':[0,1,2]},'parity':[1,1,1],
            'operators':{'n':{'matrix':np.diag([0,1,2]).tolist()}}}
        model=interpret(source)
        self.assertEqual(selected_states(model,resolve_charges(model,number(2))),[(2,)])

    def test_boundaries_do_not_change_local_charge_or_project_hamiltonian(self):
        source=square();source['boundary']={'q':[{'unitary':[[0,1],[1,0]]},{'unitary':[[1,0],[0,1]]}]}
        packet=prepare_numerical_study(source,number(1));model=interpret(packet['model'])
        resolved=resolve_charges(model,packet['physical_conditions'])
        self.assertEqual(resolved['charges'][0],[[0],[1]])
        selected=set(selected_states(model,resolved))
        self.assertTrue(any(destination not in selected for state in selected for destination in model.column(state)))

    def test_invalid_references_and_unsupported_charge_are_not_guessed(self):
        source=square()
        invalid=[{'charges':[{'sum':{'missing':'n'},'value':1}]},
                 {'charges':[{'sum':{'q':'missing'},'value':1}]},
                 {'charges':[{'sum':{'q':'c'},'value':1}]},
                 number(1,modulus=0),number(1,modulus=True),number({'rational':[1,2]}),
                 {'charges':[{'sum':{'q':'z'},'value':0,'modulus':2}]}]
        for declaration in invalid:
            with self.subTest(declaration=declaration),self.assertRaises(DefinitionError):
                prepare_numerical_study(source,declaration)

    def test_cli_cold_input_and_small_full_spectrum_distinguish_physical_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=square(fermion=True)
            (root/'model.json').write_text(json.dumps(source));(root/'conditions.json').write_text(json.dumps(number(1)))
            result=subprocess.run([sys.executable,'-B','-m','autotqft.lattice.numerical_input',
                str(root/'model.json'),'--conditions',str(root/'conditions.json')],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            packet=json.loads(result.stdout);model=interpret(packet['model'])
            states=list(model.full_basis());index={state:i for i,state in enumerate(states)}
            matrix=np.zeros((len(states),len(states)),dtype=np.complex128)
            for j,state in enumerate(states):
                for destination,value in model.column(state).items():matrix[index[destination],j]=complex(value)
            np.testing.assert_allclose(matrix,matrix.conj().T,rtol=0,atol=1e-14)
            selected=selected_states(model,resolve_charges(model,packet['physical_conditions']))
            positions=[index[state] for state in selected]
            self.assertEqual(len(positions),4)
            self.assertGreater(np.linalg.eigvalsh(matrix[np.ix_(positions,positions)])[0],np.linalg.eigvalsh(matrix)[0]+1)


if __name__=='__main__':
    unittest.main()
