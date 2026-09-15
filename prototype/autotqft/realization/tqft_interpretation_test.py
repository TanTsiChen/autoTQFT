"""Exact controls for the supported physical interpretation, without eigensolves."""

from copy import deepcopy
from fractions import Fraction
import json
import math
from pathlib import Path
import unittest
from unittest.mock import patch

from autotqft.realization.tqft_interpretation import (
    FOURTH_ROOT_PROFILE, SELF_DUAL_PROFILE, derive_pointed_v4, derive_self_dual,
    pointed_v4_genus_dimension)
from autotqft.search import pointed_quadratic
from autotqft.search.pointed_quadratic import BICHARACTER as pointed_bicharacter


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


class SelfDualInterpretationTest(unittest.TestCase):
    def test_mixed_conjugates_preserve_exact_physical_predictions(self):
        spec=fibonacci_presentation()
        before=deepcopy(spec)
        result=derive_self_dual(spec)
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
        changed=derive_self_dual(spec)
        self.assertEqual(changed['status'],'inapplicable',changed)
        self.assertIsNone(changed['derived_data'])

    def test_shared_scalar_failure_does_not_become_a_physical_verdict(self):
        from autotqft.backends import exact_algebraic
        events=[]
        with patch.object(exact_algebraic, 'serialize',
                          side_effect=exact_algebraic.ProductExactAlgebraicOperationalUnavailable('injected exact failure')):
            result=derive_self_dual(ising_presentation(),progress=events.append)
        self.assertEqual(result['status'],'unresolved')
        self.assertIsNone(result['derived_data'])
        self.assertEqual([(x['state'],x['scalar']) for x in events if x['stage']=='encode_scalar'],
                         [('started',1),('failed',1)])

    def test_nonpointed_fixture_derives_complete_positive_predictions(self):
        spec = ising_presentation()
        before = deepcopy(spec)
        result = derive_self_dual(spec)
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
            'status':'computed','states':[{'state_index':1,'gamma_estimate_nats':math.log(2),
                                         'state_error_allowance_nats':None}]}}
        compared = finite_quantity_comparison('tee_gamma', result, measurement, {})
        self.assertEqual(compared['status'],'compared')
        self.assertEqual(compared['states'][0]['difference_nats'],0.)
        self.assertIsNone(compared['states'][0]['within_stated_numerical_allowance'])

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
        result=derive_self_dual(changed)
        self.assertEqual(result['status'],'interpreted',result)
        data=result['derived_data']
        self.assertEqual(data['vacuum_index'],1)
        self.assertEqual(data['labels'],changed['labels'])
        self.assertEqual(data['chiral_central_charge_mod_8'],{'rat':[15,2]})
        self.assertEqual(data['twists'][2]['root_index'],7)

    def test_pointed_overlap_and_observer_failure(self):
        spec=presentation('0010')
        events=[]
        result=derive_self_dual(spec,progress=events.append)
        self.assertEqual(result['status'],'interpreted',result)
        old=derive_pointed_v4(spec)['derived_data']
        data=result['derived_data']
        self.assertEqual(data['twists'],[{'rat':[x,1]} for x in old['twists']])
        self.assertEqual(data['normalized_S'],[[{'rat':x['rational']} for x in row] for row in old['normalized_S']])
        completed=[e for e in events if e['stage']=='unitary_F_blocks' and e['state']=='progress']
        self.assertEqual([e['completed'] for e in completed],list(range(1,4**4+1)))
        self.assertEqual(completed[-1]['total'],4**4)
        def broken_observer(event):
            raise OSError('observation failed')
        self.assertEqual(derive_self_dual(spec,progress=broken_observer),result)

    def test_explicit_zero_fusion_rows_do_not_request_nonexistent_R(self):
        spec=presentation('0010')
        before=derive_self_dual(spec)
        spec['N'].append([spec['unit'],spec['unit'],spec['labels'][1],0])
        self.assertEqual(derive_self_dual(spec),before)

    def test_changed_metric_and_near_unit_R_are_not_rounded_into_success(self):
        spec=ising_presentation()
        spec['F']['sigma|sigma|sigma|sigma|1|1']={'coeffs':[-2,0,1],'root_order':'real_imag_lex_exact@v1','root_index':2}
        result=derive_self_dual(spec)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIn('not unitary',result['reason'])
        spec=presentation('0010')
        spec['R'][next(iter(spec['R']))]={'rat':[2**50+1,2**50]}
        result=derive_self_dual(spec)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIn('not unitary',result['reason'])

    def test_other_valid_cup_conventions_and_degenerate_braiding_keep_nonpredictions(self):
        spec=pointed_quadratic.V4.construct(pointed_quadratic.V4.build_parameter([1,3],0))['body']['spec']
        self.assertEqual(derive_pointed_v4(spec,profile=FOURTH_ROOT_PROFILE)['status'],'interpreted')
        result=derive_self_dual(spec)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIn('positive-cup',result['reason'])
        self.assertIsNone(result['derived_data'])
        spec=presentation('0010')
        spec['R']={k:{'rat':[1,1]} for k in spec['R']}
        result=derive_self_dual(spec)
        self.assertEqual(result['diagnostics']['transparent_simple_objects'],spec['labels'])
        self.assertIsNone(result['derived_data'])

    def test_changed_scalar_and_incomplete_data_stay_explicit(self):
        spec=presentation('0010')
        # This irreducible polynomial has real and imaginary roots; choosing
        # its positive real root must not reuse an all-real ordering assumption.
        spec['F'][next(iter(spec['F']))]={'coeffs':[-1,0,1,0,1],'root_order':'real_imag_lex_exact@v1','root_index':4}
        result=derive_self_dual(spec)
        self.assertEqual(result['status'],'inapplicable')
        self.assertIsNone(result['derived_data'])
        spec=presentation('0010')
        spec['F'].pop(next(iter(spec['F'])))
        with self.assertRaises(ValueError):
            derive_self_dual(spec)


class TQFTInterpretationTest(unittest.TestCase):
    def test_all_eight_supported_points_keep_distinct_twist_information(self):
        counts = {0: 0, 4: 0}
        for parameter in pointed_bicharacter.all_parameters():
            result = derive_pointed_v4(pointed_bicharacter.construct(parameter)["body"]["spec"])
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
        toric = derive_pointed_v4(presentation("0010"))["derived_data"]
        chiral = derive_pointed_v4(presentation("1011"))["derived_data"]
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
        data = derive_pointed_v4(changed)["derived_data"]
        self.assertEqual(data["vacuum_index"], 1)
        self.assertEqual(data["twists"], [-1, 1, 1, 1])
        self.assertEqual(data["labels"], changed["labels"])

    def test_transparent_and_non_bicharacter_inputs_do_not_get_modular_predictions(self):
        trivial = presentation("0010")
        trivial["R"] = {k: {"rat": [1, 1]} for k in trivial["R"]}
        result = derive_pointed_v4(trivial)
        self.assertEqual(result["status"], "inapplicable")
        self.assertEqual(result["diagnostics"]["transparent_simple_objects"], trivial["labels"])
        self.assertIsNone(result["derived_data"])
        broken = presentation("0010")
        key = next(iter(broken["R"]))
        broken["R"][key] = {"rat": [-broken["R"][key]["rat"][0], 1]}
        result = derive_pointed_v4(broken)
        self.assertEqual(result["status"], "inapplicable")
        self.assertIn("bicharacter", result["reason"])

    def test_nontrivial_associator_remains_outside_the_selected_profile(self):
        parameter = pointed_quadratic.V4.build_parameter([1, 3], 1)
        spec = pointed_quadratic.V4.construct(parameter)["body"]["spec"]
        result = derive_pointed_v4(spec)
        self.assertEqual(result["status"], "unsupported")
        self.assertIsNone(result["derived_data"])
        self.assertIn("F=1", result["reason"])

    def test_fourth_root_profile_against_quadratic_form_on_all_32_parameters(self):
        counts = {"interpreted": 0, "inapplicable": 0}
        coordinates = ((0, 0), (1, 0), (0, 1), (1, 1))
        for parameter in pointed_quadratic.V4.all_parameters():
            spec = pointed_quadratic.V4.construct(parameter)["body"]["spec"]
            result = derive_pointed_v4(spec, profile=FOURTH_ROOT_PROFILE)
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
            data = derive_pointed_v4(spec, profile=FOURTH_ROOT_PROFILE)["derived_data"]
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
        before = derive_pointed_v4(spec, profile=FOURTH_ROOT_PROFILE)["derived_data"]
        after = derive_pointed_v4(changed, profile=FOURTH_ROOT_PROFILE)["derived_data"]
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
            result = derive_pointed_v4(spec, profile=FOURTH_ROOT_PROFILE)
            self.assertEqual(result["status"], "unsupported")
            self.assertIsNone(result["derived_data"])

    def test_general_genus_prediction_has_no_finite_lattice_exactness_claim(self):
        for genus, expected in ((0, 1), (1, 4), (2, 16), (5, 1024)):
            self.assertEqual(pointed_v4_genus_dimension(genus), expected)
        for invalid in (-1, True, 1.0, "1"):
            with self.assertRaises(ValueError):
                pointed_v4_genus_dimension(invalid)
        data = derive_pointed_v4(presentation("0010"))["derived_data"]
        self.assertEqual(data["closed_surface_ground_space"]["finite_lattice_exact_degeneracy"], "not_implied")


if __name__ == "__main__":
    unittest.main()
