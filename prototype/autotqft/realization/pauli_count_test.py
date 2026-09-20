"""Independent dense controls for complete Pauli character counts and bounds."""

from copy import deepcopy
from fractions import Fraction
from itertools import product
import os
import sys
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.realization import dense_reference as dense, pauli_count as count, low_energy as low, low_energy_run as run
from autotqft.realization.matrix_free_test import EXAMPLES, MEMORY, physical
from autotqft.lattice.expressions import load


def value(encoded):
    return Fraction(*encoded["rational"])


def dimer():
    return {
        "format": "lattice-model@v2", "units": {"energy": "J", "length": "a"},
        "lattice": {"vectors": [[1]], "basis": [{"id": "s", "position": [0]}]},
        "local_spaces": {"q": {"basis": {"states": [0, 1]}, "operators": {
            "X": {"matrix": [[0, 1], [1, 0]]},
            "Y": {"matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]},
            "Z": {"matrix": [[1, 0], [0, -1]]}}}},
        "assignment": {"s": "q"},
        "domains": {"bond": {"members": ["a", "b"], "patterns": [{"id": "neighbor", "members": {
            "a": {"basis": "s", "offset": [0]}, "b": {"basis": "s", "offset": [1]}}}]}},
        "terms": [{"id": p, "domain": "bond", "coefficient": 1 if p == "Z" else {"parameter": "g"},
                   "operators": [["q", p, "a"], ["q", p, "b"]]} for p in ("X", "Y", "Z")],
        "instance": {"shape": [2], "periodic": [False], "parameters": {"g": 2}}}


def toric():
    document = load(EXAMPLES / "edge-qubits.json")
    document["terms"] = document["terms"][:2]
    document["instance"]["parameters"] = {"Jv": 1, "Jp": 1}
    return document


class PauliCountTest(unittest.TestCase):
    def test_isolated_block_isometry_matches_full_matrices_under_clifford_changes(self):
        import sympy as sp
        from autotqft.realization import pauli_reference as ref
        from autotqft.realization.pauli_reference_test import gate_matrix, dense_sum
        doc = load(EXAMPLES/'binary-cell.json'); doc['instance']['shape'] = [2,1]
        model = dense.interpret(doc)
        paulis = {(0,0): sp.eye(2), (1,0): sp.Matrix([[0,1],[1,0]]),
                  (0,1): sp.diag(1,-1), (1,1): sp.Matrix([[0,-sp.I],[sp.I,0]])}
        base = {(0,1): Fraction(-10), (0,2): Fraction(-20), (0,3): Fraction(-30),
                (4,1): Fraction(1,5), (12,12): Fraction(-2,7), (0,8): Fraction(3,11)}
        for seed in range(1900,1912):
            rng = np.random.default_rng(seed)
            terms = dict(base)
            for _ in range(12):
                kind = str(rng.choice(['h','s','cx','swap']))
                a,b = map(int,rng.choice(4,2,replace=False))
                gate = (kind,a) if kind in {'h','s'} else (kind,a,b)
                terms = {ref.conjugate(p,gate)[0]: c*ref.conjugate(p,gate)[1] for p,c in terms.items()}
            products = {tuple((i,sp.ImmutableMatrix(paulis[(x>>i&1,z>>i&1)]))
                             for i in range(4) if ((x|z)>>i)&1): sp.Rational(c.numerator,c.denominator)
                        for (x,z),c in terms.items()}
            with patch.object(count,'exact_local_products',return_value=(model,products)):
                plan = count.isolated_reference_block(doc,memory_bytes=MEMORY,max_sectors=16,
                                                       reference_coefficient_floor=5)
            self.assertEqual(plan['status'],'isolated_invariant_block')
            self.assertEqual((plan['physical_dimension'],plan['block_dimension'],plan['rank']),(16,4,2))
            full = dense_sum(terms,4)
            reduced = dense_sum({(r['x'],r['z']):value(r['coefficient']) for r in plan['terms']},2)
            u = np.eye(16,dtype=np.complex128)
            for gate in plan['circuit']:
                u = gate_matrix(gate,4) @ u
            char = plan['character']; fixed = sum((char>>i&1) << (1-i) for i in range(2))
            embedding = np.zeros((16,4),dtype=np.complex128)
            embedding[fixed*4:(fixed+1)*4] = np.eye(4)
            lift = u.conj().T @ embedding
            np.testing.assert_allclose(lift.conj().T @ lift,np.eye(4),atol=2e-14,rtol=0)
            np.testing.assert_allclose(full @ lift,lift @ reduced,atol=2e-12,rtol=0)
            np.testing.assert_allclose(np.linalg.eigvalsh(reduced),np.linalg.eigvalsh(full)[:4],atol=2e-12,rtol=0)

    def test_isolated_ququart_block_requires_invariance_and_exterior_separation(self):
        from autotqft.realization.observables_test import two_spins
        from autotqft.realization.pauli_reference_test import dense_sum
        doc = two_spins()
        doc['local_spaces']['Q'] = {'basis':{'states':[0,1,2,3]}, 'operators':{
            'Z':{'matrix':np.diag([1,1,-1,-1]).tolist()},
            'L':{'matrix':[[0,1,0,0],[1,0,0,0],[0,0,0,1],[0,0,1,0]]},
            'X':{'matrix':[[0,0,1,0],[0,0,0,1],[1,0,0,0],[0,1,0,0]]}}}
        doc['terms'][0]['coefficient'] = -10
        doc['terms'] += [{'id':'z','domain':'cells','coefficient':-1,'operators':[['Q','Z','a']]},
            {'id':'logical','domain':'cells','coefficient':{'rational':[-1,5]},'operators':[['Q','L','a']]}]
        original = deepcopy(doc)
        plan = count.isolated_reference_block(doc,memory_bytes=MEMORY,max_sectors=2,reference_coefficient_floor=5)
        self.assertEqual(doc,original)
        self.assertEqual(plan['status'],'isolated_invariant_block')
        self.assertEqual(plan['physical_factor_dimensions'],[4,4])
        full = dense.solve(doc,max_dimension=16,tolerance=1e-10)
        reduced = dense_sum({(r['x'],r['z']):value(r['coefficient']) for r in plan['terms']},3)
        np.testing.assert_allclose(np.linalg.eigvalsh(reduced),full.energies[:8],atol=1e-12)
        doc['terms'][-1]['operators'][0][1] = 'X'
        declined = count.isolated_reference_block(doc,memory_bytes=MEMORY,max_sectors=2,reference_coefficient_floor=5)
        self.assertTrue(declined['count_evidence']['intervals'])
        self.assertEqual(declined['status'],'unavailable')
        self.assertIn('does not commute',declined['reason'])
        doc = deepcopy(original);doc['terms'][-1]['coefficient'] = -100
        self.assertEqual(count.isolated_reference_block(doc,memory_bytes=MEMORY,max_sectors=2,
            reference_coefficient_floor=5)['status'],'unavailable')
        for floor in (None,True,-1,.1):
            with self.assertRaises(ValueError):
                count.isolated_reference_block(original,memory_bytes=MEMORY,max_sectors=2,
                                                reference_coefficient_floor=floor)

    def test_isolated_block_never_selects_one_of_several_ground_characters(self):
        import sympy as sp
        doc=load(EXAMPLES/'binary-cell.json');doc['instance']['shape']=[2,1]
        model=dense.interpret(doc);z=sp.ImmutableMatrix(sp.diag(1,-1))
        # A frustrated triangle has three minimizing reference characters.
        # The fourth physical qubit remains free; all twelve low states count.
        products={tuple((i,z) for i in pair):sp.Integer(10) for pair in [(0,1),(0,2),(1,2)]}
        with patch.object(count,'exact_local_products',return_value=(model,products)):
            plan=count.isolated_reference_block(doc,memory_bytes=MEMORY,max_sectors=4,
                                                 reference_coefficient_floor=5)
        self.assertEqual(plan['count_evidence']['reference_ground_multiplicity'],12)
        self.assertEqual(plan['count_evidence']['intervals'][0]['count'],12)
        self.assertEqual(plan['status'],'unavailable')
        self.assertIn('not one complete character',plan['reason'])
        self.assertNotIn('terms',plan)

    def test_complete_binary_local_words_and_mixed_factor_order(self):
        import sympy as sp
        paulis = [sp.eye(2), sp.Matrix([[0,1],[1,0]]),
                  sp.Matrix([[0,-sp.I],[sp.I,0]]), sp.diag(1,-1)]
        for width in (1,2,3):
            for word in product(range(4), repeat=width):
                matrix = sp.ImmutableMatrix(sp.kronecker_product(*(paulis[i] for i in word)))
                for scale in (sp.Rational(-3,7), sp.I, sp.sqrt(2)):
                    products = {((0,sp.ImmutableMatrix(scale*matrix)),):sp.Rational(3,5)/scale}
                    terms = count.rational_pauli_terms(products,dimensions=[2**width])
                    x = sum(1 << i for i,letter in enumerate(word) if letter in (1,2))
                    z = sum(1 << i for i,letter in enumerate(word) if letter in (2,3))
                    self.assertEqual(terms,{(x,z):Fraction(3,5)})
        for words in (((1,2),(3,)),((2,),(1,3,2)),((3,1),(),(2,))):
            matrices = [sp.ImmutableMatrix(sp.kronecker_product(*(paulis[i] for i in word)))
                        if word else sp.ImmutableMatrix([[1]]) for word in words]
            products = {tuple(enumerate(matrices)):sp.Rational(-2,7)}
            terms = count.rational_pauli_terms(products,dimensions=[m.rows for m in matrices])
            n = sum(len(word) for word in words)
            reconstructed = sp.zeros(2**n)
            for (x,z),coefficient in terms.items():
                letters = [paulis[{(0,0):0,(1,0):1,(1,1):2,(0,1):3}[(x>>i&1,z>>i&1)]] for i in range(n)]
                reconstructed += sp.Rational(coefficient.numerator,coefficient.denominator)*sp.kronecker_product(*letters)
            self.assertEqual(reconstructed,sp.Rational(-2,7)*sp.kronecker_product(*matrices))

    def test_binary_coordinates_refuse_non_pauli_words_and_any_nonzero_defect(self):
        import sympy as sp
        cases = [sp.eye(3),sp.diag(1,1,1,2),
                 sp.Matrix([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]])]
        defect = sp.eye(4);defect[0,1]=sp.Rational(1,10**30)
        cases.append(defect)
        for matrix in cases:
            with self.assertRaises(dense.ReferenceUnavailable):
                count.rational_pauli_terms({((0,sp.ImmutableMatrix(matrix)),):sp.Integer(1)},dimensions=[matrix.rows])

    def test_ququart_coarse_reference_counts_all_states_and_all_omitted_terms(self):
        from autotqft.realization.observables_test import two_spins
        doc = two_spins()
        doc['local_spaces']['Q'] = {'basis':{'states':[0,1,2,3]},'parity':[1,1,1,1],
            'operators':{'Z':{'matrix':np.diag([1,1,-1,-1]).tolist()},
                         'X':{'matrix':[[0,0,1,0],[0,0,0,1],[1,0,0,0],[0,1,0,0]]}}}
        doc['terms'][0]['coefficient']=-10
        doc['terms'] += [{'id':'z','domain':'cells','coefficient':-1,'operators':[['Q','Z','a']]},
                         {'id':'x','domain':'cells','coefficient':{'rational':[-1,5]},'operators':[['Q','X','a']]}]
        original=deepcopy(doc)
        fine=count.interval_counts(doc,memory_bytes=MEMORY,max_sectors=2,requested_count=8)
        self.assertEqual(fine['status'],'unavailable')
        result=count.interval_counts(doc,memory_bytes=MEMORY,max_sectors=2,requested_count=8,
                                     reference_coefficient_floor=5)
        reference=dense.solve(doc,max_dimension=16,tolerance=1e-10)
        self.assertEqual(result['status'],'counted_reference')
        self.assertEqual(result['pauli_coordinates']['binary_factor_widths'],[2,2])
        self.assertEqual(result['dimension'],16)
        self.assertEqual(result['counted_sectors']*result['sector_multiplicity'],16)
        self.assertEqual(value(result['perturbation_norm_upper_bound']),Fraction(6,5))
        self.assertEqual(result['reference_terms']+result['perturbation_terms'],3)
        self.assertEqual([r['count'] for r in result['intervals']],[8])
        for row in result['intervals']:
            q=row['count']
            self.assertEqual(np.count_nonzero(reference.energies<float(value(row['threshold']))),q)
            self.assertGreaterEqual(reference.energies[q]-reference.energies[q-1],float(value(row['gap_lower_bound'])))
        self.assertEqual(np.count_nonzero(np.isclose(reference.energies,reference.energies[0],atol=1e-10,rtol=0)),4)
        self.assertEqual(doc,original)  # The isolated eight-state band is not a ground-space count.
        doc['terms']= [doc['terms'][0],{**doc['terms'][2],'coefficient':-10}]
        loose=count.interval_counts(doc,memory_bytes=MEMORY,max_sectors=2,requested_count=8,
                                    reference_coefficient_floor=5)
        self.assertEqual(loose['intervals'],[])  # An insufficient bound never becomes a positive gap.
        for floor in (-1,0.1,float('nan')):
            with self.assertRaises(ValueError):
                count.interval_counts(doc,memory_bytes=MEMORY,max_sectors=2,requested_count=8,
                                      reference_coefficient_floor=floor)

    @unittest.skipUnless(sys.platform == "darwin" and os.environ.get("JULIA_BIN"), "Configured confined Julia required")
    def test_shared_native_primitives_preserve_complete_numerical_outputs(self):
        cases = []
        for je, jm in ((1, 1), (1, 2), (0, 1), (1, 0), (0, 0), (-1, 2)):
            doc = toric()
            doc["instance"]["parameters"] = {"Jv": je, "Jp": jm}
            cases.append((doc, 64, 256))
        cases.extend([(dimer(), 4, 4), (physical("edge-qubits"), 256, 256), (toric(), 2, 256)])
        cases = [(doc, limit, requested, None) for doc, limit, requested in cases]
        from autotqft.realization.observables_test import two_spins
        ququart = two_spins()
        ququart['local_spaces']['Q'] = {'basis': {'states': [0,1,2,3]}, 'operators': {
            'Z': {'matrix': np.diag([1,1,-1,-1]).tolist()},
            'X': {'matrix': [[0,0,1,0],[0,0,0,1],[1,0,0,0],[0,1,0,0]]}}}
        ququart['terms'][0]['coefficient'] = -10
        ququart['terms'] += [{'id': 'z', 'domain': 'cells', 'coefficient': -1, 'operators': [['Q','Z','a']]},
                            {'id': 'x', 'domain': 'cells', 'coefficient': {'rational': [-1,5]}, 'operators': [['Q','X','a']]}]
        cases.extend([(ququart, 16, 16, None), (ququart, 2, 8, 5)])
        totals = {"python": 0., "julia": 0.}
        peak = 0
        for doc, limit, requested, floor in cases:
            options = dict(memory_bytes=MEMORY, max_sectors=limit, requested_count=requested,
                           reference_coefficient_floor=floor)
            expected = count.interval_counts(doc, **options)
            actual = count.interval_counts(doc, pauli_backend="julia", **options)
            totals["python"] += expected.pop("seconds")
            totals["julia"] += actual.pop("seconds")
            execution = actual.pop("native_execution")
            peak = max(peak, execution.get("peak_sampled_rss", 0))
            with self.subTest(parameters=doc["instance"]["parameters"], limit=limit):
                self.assertEqual(execution["status"], "completed", execution)
                self.assertEqual(actual, expected)
        print("\nComplete Pauli comparison: %d cases, python %.3fs, julia %.3fs, native peak %d bytes" %
              (len(cases), totals["python"], totals["julia"], peak), flush=True)

    def test_selected_native_failure_never_falls_back_to_baseline(self):
        for status in ("unavailable", "resource_limit", "implementation_failure"):
            with patch.object(count, "native_reference", return_value={"status": status, "execution": {"status": status}}), \
                    patch.object(count, "_baseline_characters", side_effect=AssertionError("No fallback")):
                result = count.interval_counts(physical("edge-qubits"), memory_bytes=MEMORY,
                    max_sectors=256, requested_count=8, pauli_backend="julia")
            self.assertEqual(result["status"], "unavailable")
            self.assertEqual(result["counted_sectors"], 0)
            self.assertEqual(result["native_execution"]["status"], status)

    def test_four_qubit_dependent_characters_against_dense_matrix_products(self):
        import sympy as sp
        doc = load(EXAMPLES / "binary-cell.json")
        doc["instance"]["shape"] = [2, 1]
        model = dense.interpret(doc)
        self.assertEqual(model.dimension, 16)
        paulis = [sp.ImmutableMatrix(sp.eye(2)), sp.ImmutableMatrix([[0, 1], [1, 0]]),
                  sp.ImmutableMatrix([[0, -sp.I], [sp.I, 0]]), sp.ImmutableMatrix(sp.diag(1, -1))]
        dense_paulis = {}
        for word in product(range(4), repeat=4):
            matrix = np.array([[1.]])
            for letter in word:
                matrix = np.kron(matrix, np.array(paulis[letter], complex))
            dense_paulis[word] = matrix
        generators = [dense_paulis[word] for word in [(1, 1, 0, 0), (3, 3, 0, 0), (0, 0, 1, 1), (0, 0, 3, 3)]]
        # Form the group by independent ordinary dense multiplication. The
        # scalar match keeps signs such as XX*ZZ=-YY outside the bit routine.
        for seed in (15, 21, 38):
            rng, terms, matrix = np.random.default_rng(seed), {}, np.zeros((16, 16), complex)
            for mask in range(16):
                element = np.eye(16, dtype=complex)
                for j, generator in enumerate(generators):
                    if mask & (1 << j):
                        element = element @ generator
                weight = int(rng.integers(-6, 7))
                matrix += weight * element
                for word, pauli in dense_paulis.items():
                    sign = np.trace(pauli.conj().T @ element).real / 16
                    if abs(sign) == 1:
                        terms[tuple((axis, paulis[letter]) for axis, letter in enumerate(word) if letter)] = sp.Integer(weight * int(sign))
                        break
            with patch.object(count, "exact_local_products", return_value=(model, terms)):
                result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=16, requested_count=16)
            actual = sorted(float(value(band["energy"])) for band in result["reference_low_bands"]
                            for _ in range(band["multiplicity"]))
            np.testing.assert_allclose(actual, np.linalg.eigvalsh(matrix), atol=1e-12)
            self.assertEqual(result["counted_sectors"] * result["sector_multiplicity"], 16)

    def test_count_catches_consistently_missing_ground_partner(self):
        doc = physical("edge-qubits")
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        def missing(operator, initial, requested, **kwargs):
            indices = [0, 1, 2, *range(4, requested+1)]
            return reference.energies[indices], reference.states[:, indices], {"status": "returned"}
        with patch.object(low.slepc_solver, "solve", side_effect=missing):
            result = low.solve_iterative(doc, initial_count=4, max_count=8, memory_bytes=MEMORY,
                                          count_max_sectors=256)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.window["reason"], "independent_interval_count_conflict")
        self.assertEqual(result.window["diagnostic_candidates"], [])
        self.assertTrue(result.quality["interval_count_evidence"]["frame_conflict"])
        self.assertEqual(result.quality["interval_count_evidence"]["frame_checks"][0]["returned_below"], 3)
        run.validate_prefix_evidence(result.summary())
        promoted = deepcopy(result.summary())
        promoted["window"]["diagnostic_candidates"] = [3]
        with self.assertRaises(ValueError):
            run.validate_prefix_evidence(promoted)

    def test_interval_subspace_support_and_bound_only_boundary(self):
        doc = physical("edge-qubits")
        result = low.solve_iterative(doc, initial_count=2, max_count=8, memory_bytes=MEMORY,
                                      count_max_sectors=256)
        checks = result.quality["interval_count_evidence"]["frame_checks"]
        self.assertEqual(checks[0]["status"], "counted_subspace_numerically_checked")
        self.assertEqual(checks[0]["count"], 4)
        self.assertEqual(result.quality["coverage"], "unresolved")
        run.validate_prefix_evidence(result.summary())
        for mutation in ("denominator", "threshold", "leakage", "zero_leakage", "separation"):
            changed = deepcopy(result.summary())
            evidence = changed["quality"]["interval_count_evidence"]
            if mutation == "denominator":
                evidence["counted_sectors"] -= 1
            elif mutation == "threshold":
                evidence["frame_checks"][0]["threshold"]["rational"][0] += 1
            elif mutation == "zero_leakage":
                evidence["frame_checks"][0]["leakage_frobenius_estimate"] = 0.
            elif mutation == "separation":
                evidence["frame_checks"][0]["exterior_separation_lower_estimate"] *= 2
            else:
                evidence["frame_checks"][0]["leakage_frobenius_estimate"] = 1.
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                run.validate_prefix_evidence(changed)

    def test_zero_identity_and_memory_bound_keep_the_full_denominator(self):
        import sympy as sp
        doc = physical("binary-cell")
        model = dense.interpret(doc)
        for products, energy in (({}, 0), ({(): sp.Rational(-7, 3)}, -7/3)):
            with patch.object(count, "exact_local_products", return_value=(model, products)):
                result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=1, requested_count=2)
            self.assertEqual(result["reference_ground_multiplicity"], model.dimension)
            self.assertEqual(float(value(result["reference_low_bands"][0]["energy"])), energy)
            self.assertEqual(result["intervals"], [])
        result = count.interval_counts(physical("edge-qubits"), memory_bytes=count.RUNTIME_ALLOWANCE_BYTES+20000,
                                       max_sectors=256, requested_count=8)
        reference = count.interval_counts(physical("edge-qubits"), memory_bytes=MEMORY,
                                          max_sectors=256, requested_count=8)
        self.assertEqual(result['counted_sectors'], reference['counted_sectors'])
        self.assertGreater(result['counted_sectors'], 0)
        self.assertEqual(result['intervals'], reference['intervals'])
        with self.assertRaises(ValueError):
            count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=256, requested_count=model.dimension+1)

    def test_character_signs_and_multiplicities_match_complete_independent_matrices(self):
        doc = load(EXAMPLES / "binary-cell.json")
        doc["instance"]["shape"] = [1, 1]
        doc["local_spaces"]["Q"]["operators"].update(
            X={"matrix": [[0, 1], [1, 0]]}, Y={"matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]})
        for suffix in ("X", "Y"):
            doc["terms"] = [{"id": "one", "domain": "cells", "coefficient": -2,
                             "operators": [["Q", suffix, "a"]]}]
            result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=256, requested_count=2)
            reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
            bands = [(float(value(b["energy"])), b["multiplicity"]) for b in result["reference_low_bands"]]
            self.assertEqual(bands[0], (-2., 2))
            self.assertEqual(result["reference_rank"], 1)
            for row in result["intervals"]:
                self.assertEqual(np.count_nonzero(reference.energies < float(value(row["threshold"]))), row["count"])

    def test_dependent_pauli_product_has_correct_minus_sign(self):
        # XX * ZZ = -YY; all three commute, but only two are independent.
        import sympy as sp
        doc = load(EXAMPLES / "binary-cell.json")
        doc["instance"]["shape"] = [1, 1]
        model = dense.interpret(doc)
        x, y, z = sp.ImmutableMatrix([[0, 1], [1, 0]]), sp.ImmutableMatrix([[0, -sp.I], [sp.I, 0]]), sp.ImmutableMatrix(sp.diag(1, -1))
        products = {((0, x), (1, x)): sp.Integer(-2), ((0, z), (1, z)): sp.Integer(-3),
                    ((0, y), (1, y)): sp.Integer(-5)}
        with patch.object(count, "exact_local_products", return_value=(model, products)):
            result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=4, requested_count=4)
        expected = np.linalg.eigvalsh(-2*np.kron(np.array(x,complex), np.array(x,complex))
                                     -3*np.kron(np.array(z,complex), np.array(z,complex))
                                     -5*np.kron(np.array(y,complex), np.array(y,complex)))
        actual = sorted(e for band in result["reference_low_bands"]
                        for e in [float(value(band["energy"]))] * band["multiplicity"])
        np.testing.assert_allclose(actual, expected, atol=1e-12)
        self.assertEqual(result["reference_rank"], 2)
        self.assertEqual(result["counted_sectors"], 4)

    def test_square_edge_count_and_nonseparating_perturbations(self):
        doc = load(EXAMPLES / "edge-qubits.json")
        doc["instance"]["parameters"].update(hx={"rational": [1, 20]}, hz={"rational": [3, 100]})
        original = deepcopy(doc)
        result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=65536, requested_count=8)
        self.assertEqual(doc, original)
        self.assertEqual(result["reference_ground_multiplicity"], 4)
        self.assertEqual(value(result["perturbation_norm_upper_bound"]), Fraction(16, 25))
        self.assertEqual(result["intervals"][0]["count"], 4)
        self.assertEqual(value(result["intervals"][0]["threshold"]), -6)
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        for row in result["intervals"]:
            self.assertEqual(np.count_nonzero(reference.energies < float(value(row["threshold"]))), row["count"])
        doc["instance"]["parameters"].update(hx={"rational": [1, 5]}, hz={"rational": [13, 100]})
        result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=65536, requested_count=8)
        self.assertEqual(result["status"], "counted_reference")
        self.assertEqual(result["intervals"], [])

    def test_complete_denominator_refusal_and_unsupported_local_factors(self):
        doc = physical("edge-qubits")
        refused = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=2, requested_count=8)
        self.assertEqual(refused["status"], "unavailable")
        self.assertEqual(refused["counted_sectors"], 0)
        self.assertEqual(refused["intervals"], [])
        doc = load(EXAMPLES / "binary-cell.json")
        doc["local_spaces"]["Q"]["operators"]["M"] = {"matrix": [[1, 2], [2, 3]]}
        doc["terms"] = [{"id": "general", "domain": "cells", "coefficient": 1,
                         "operators": [["Q", "M", "a"]]}]
        result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=256, requested_count=2)
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("scalar Pauli", result["reason"])
        for invalid in (True, 0, -1):
            with self.assertRaises(ValueError):
                count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=invalid, requested_count=2)


if __name__ == "__main__":
    unittest.main()
