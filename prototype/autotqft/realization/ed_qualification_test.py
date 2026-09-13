"""Complete-spectrum adversaries for the actual iterative ED and gap policy.

The fixed finite cohort measures false acceptance and useful recovery. It is
not a statistical estimate of an implementation-wide missed-state probability.
Only the Hamiltonian factory is replaced; native eigensolvers, independent
starts, window growth, complement probes and gap assessment all execute.
"""

from unittest.mock import patch
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile

import numpy as np

from autotqft.lattice import load
from autotqft.lattice.model import interpret
from autotqft.realization import ed_local_controls, ed_qualification as qualification, low_energy as low, low_energy_run, spectral_window
from autotqft.realization.matrix_free import Hamiltonian
from autotqft.realization.matrix_free_test import EXAMPLES


def _controlled_spectrum_solve(matrix, norm_bound, seed):
    # Preserve this adversary's original analytically known operator bound.
    # A fresh process changes neither the input nor the solver allocation.
    document = load(EXAMPLES / "edge-qubits.json")
    model = interpret(document)
    operator = Hamiltonian(model, {}, {"status":"exact", "method":"complete_synthetic_control"},
        memory_bytes=2**30, chunk_rows=len(matrix), observer=None)
    operator.dtype = matrix.dtype
    operator.norm_bound = norm_bound
    operator._matmat = lambda v: matrix @ v
    operator.diagonal = lambda: np.diag(matrix).real.copy()
    with patch.object(low, "compile_hamiltonian", return_value=operator):
        result = low.solve_iterative(document, initial_count=2, minimum_count=8,
            max_count=24, memory_bytes=2**30, max_iterations=160,
            seed=seed, solver="default", count_max_sectors=0)
    return result.summary(), result.energies, result.states


def _without_reassessment(case):
    with patch.object(spectral_window, 'reassess_polynomial', return_value=None):
        return qualification.run_case(case)


class LowestEigenpairQualificationTest(unittest.TestCase):
    def test_original_optional_backend_multiplets_use_the_common_standard_policy(self):
        # These unchanged Hamiltonians and required cuts came from the former
        # ARPACK/PRIMME public-path controls. Library-specific calling details
        # are retired; the scientific obligations survive the default cutover.
        cases = [('spin_one', 96000, {'sites': 5}, [11]),
                 ('nested', 1400, {'qubits': 8}, [1, 3, 7]),
                 ('nested', 1401, {'qubits': 8}, [1, 2]),
                 ('spin_one', 1401, {'sites': 5}, [1, 3, 11])]
        for family, seed, size, required in cases:
            with self.subTest(family=family, seed=seed):
                case = qualification.make_case(family, seed, **size)
                case['required_counts'] = sorted(set(case['required_counts']+required))
                assessment, summary = qualification.run_case_isolated(case)
                self.assertEqual(assessment['errors'], [], assessment)
                self.assertTrue(set(required).issubset(assessment['accepted_counts']), assessment)
                low_energy_run.validate_prefix_evidence(summary)

    def test_original_forced_twenty_four_state_requests_match_the_full_spectrum(self):
        for seed in (196000, 196003):
            with self.subTest(seed=seed):
                case = qualification.make_case('spin_one', 96000, sites=5)
                case['options'].update(minimum_count=24, seed=seed, preconditioner='none')
                assessment, summary = qualification.run_case_isolated(case)
                self.assertEqual(summary['window']['requested_count'], 24)
                self.assertEqual(assessment['returned_count'], 24)
                self.assertEqual(assessment['eigenpair_comparison']['status'], 'passed', assessment)
                low_energy_run.validate_prefix_evidence(summary)

    def test_short_return_does_not_make_uncertain_reference_vacuously_adequate(self):
        exact, basis = np.array([0., 1., 1.+1e-12, 3.]), np.eye(4)
        c, s = np.cos(.02), np.sin(.02)
        reference = basis.copy()
        reference[:, 1:3] = reference[:, 1:3] @ np.array([[c, -s], [s, c]])
        for returned in (0, 1, 3):
            with self.subTest(returned=returned):
                compared = qualification.assess_eigenpairs(exact[:returned], basis[:, :returned],
                    exact, reference, requested_count=3, energy_tolerance=1e-10,
                    subspace_tolerance=1e-5, cluster_tolerance=1e-14)
                self.assertEqual(compared['status'], 'failed')
                audit = qualification.reference_subspace_precision(np.diag(exact), exact, reference,
                    compared['clusters'], subspace_tolerance=1e-5)
                self.assertEqual(audit['status'], 'unresolved_reference_precision')
                self.assertEqual([x['first_index'] for x in audit['clusters']], [0, 1, 2])

    def test_empty_reference_scope_cannot_claim_adequate_precision(self):
        with self.assertRaisesRegex(ValueError, 'nonempty.*cluster'):
            qualification.reference_subspace_precision(np.eye(4), np.ones(4), np.eye(4), [],
                subspace_tolerance=1e-5)

    def test_matching_reference_at_state_tolerance_still_needs_physical_pair_accuracy(self):
        exact, basis = np.array([0., 1., 2., 3.]), np.eye(4)
        angle = 1e-6
        rotated = basis.copy()
        rotated[:, :2] = basis[:, :2] @ np.array([[np.cos(angle), -np.sin(angle)],
                                                  [np.sin(angle), np.cos(angle)]])
        args = dict(requested_count=2, energy_tolerance=1e-8, subspace_tolerance=1e-5, cluster_tolerance=1e-10)
        reference_only = qualification.assess_eigenpairs(exact[:2], rotated[:, :2], exact, basis, **args)
        self.assertEqual(reference_only['status'], 'passed')
        physical = qualification.assess_eigenpairs(exact[:2], rotated[:, :2], exact, basis,
            **args, hamiltonian=np.diag(exact), residual_tolerance=1e-8)
        self.assertEqual(physical['status'], 'failed')
        self.assertEqual(physical['errors'], [{'kind': 'physical_pair_requirement_failed'}])
        self.assertAlmostEqual(physical['physical_pair_check']['maximum_relative_residual'], np.sin(angle))
        correct = qualification.assess_eigenpairs(exact[:2], basis[:, :2], exact, basis,
            **args, hamiltonian=np.diag(exact), residual_tolerance=1e-8)
        self.assertEqual(correct['status'], 'passed')

    def test_complete_sector_spectrum_needs_only_the_complete_measured_clusters(self):
        exact = np.array([0., 0., 1., 1., 1., 2., 3., 4.])
        basis = np.linalg.qr(np.random.default_rng(9181).normal(size=(8, 8))+
                             1j*np.random.default_rng(9182).normal(size=(8, 8)))[0]
        states = basis.copy()
        states[:, 2:5] = basis[:, 2:5]@np.linalg.qr(np.random.default_rng(9183).normal(size=(3, 3)))[0]
        for count, retained in [(1, 2), (3, 5), (5, 5), (6, 6)]:
            with self.subTest(count=count, retained=retained):
                full = self.compare(exact[:count], states[:, :count], exact, basis, count)
                prefix = self.compare(exact[:count], states[:, :count], exact, basis[:, :retained], count)
                self.assertEqual(full, prefix)
                self.assertEqual(prefix['status'], 'passed')
        # Correct energies still cannot hide a direction from a higher cluster.
        wrong = self.compare(exact[:3], basis[:, [0, 1, 5]], exact, basis[:, :5], 3)
        self.assertEqual(wrong['status'], 'failed')

    def test_incomplete_reference_boundary_or_physical_denominator_is_refused(self):
        exact, basis = np.array([0., 0., 1., 1., 1., 2.]), np.eye(6)
        for count, retained in [(1, 1), (3, 3), (3, 4), (6, 5)]:
            with self.subTest(count=count, retained=retained):
                with self.assertRaisesRegex(ValueError, 'every direction'):
                    self.compare(exact[:count], basis[:, :count], exact, basis[:, :retained], count)
        with self.assertRaisesRegex(ValueError, 'complete ordered reference'):
            self.compare(exact[:3], basis[:, :3], exact[:5], basis[:, :5], 3)

    def test_conditioned_reference_repairs_origin_without_relabeling_original_failure(self):
        case = qualification.make_case('energy_offset', 52000, qubits=8)
        matrix = case['matrix'].copy()
        origin = float(np.mean(matrix.diagonal().real))
        matrix[np.diag_indices(len(matrix))] -= origin
        values, states = np.linalg.eigh(matrix)
        count = case['options']['max_count']
        raw = qualification.assess_eigenpairs(values[:count]+origin, states[:, :count],
            case['oracle_values'], case['oracle_states'], requested_count=count,
            energy_tolerance=4*case['oracle_resolution'],
            subspace_tolerance=case['options']['subspace_tolerance'],
            cluster_tolerance=4*case['oracle_resolution'])
        self.assertEqual(raw['status'], 'failed')
        corrected = qualification.conditioned_reference_comparison(case, values[:count]+origin,
            states[:, :count], requested_count=count)
        self.assertEqual(corrected['status'], 'passed')
        self.assertEqual(raw['status'], 'failed')
        # An incorrect lower index remains wrong against the corrected reference.
        wrong = qualification.conditioned_reference_comparison(case, values[1:count+1]+origin,
            states[:, 1:count+1], requested_count=count)
        self.assertEqual(wrong['status'], 'failed')
        short = qualification.conditioned_reference_comparison(case, values[:count-1]+origin,
            states[:, :count-1], requested_count=count)
        self.assertEqual(short['status'], 'failed')

    def test_reference_precision_does_not_relabel_a_strict_disagreement_as_success(self):
        exact = np.array([0., 1., 1.+1e-12, 3.])
        basis = np.eye(4)
        c, s = np.cos(.02), np.sin(.02)
        reference = basis.copy()
        reference[:, 1:3] = reference[:, 1:3] @ np.array([[c, -s], [s, c]])
        compared = qualification.assess_eigenpairs(exact[:3], basis[:, :3], exact, reference,
            requested_count=3, energy_tolerance=1e-10, subspace_tolerance=1e-5, cluster_tolerance=1e-14)
        audit = qualification.reference_subspace_precision(np.diag(exact), exact, reference,
            compared['clusters'], subspace_tolerance=1e-5)
        self.assertEqual(compared['status'], 'failed')
        self.assertEqual(audit['status'], 'unresolved_reference_precision')
        self.assertEqual(audit['clusters'][0]['status'], 'adequate_estimated_precision')
        self.assertEqual([x['reference_count'] for x in compared['clusters']], [1, 1, 1])

    def test_reference_precision_is_invariant_under_exact_scalar_origins(self):
        exact = np.array([0., 1., 2., 4.])
        basis = np.eye(4)
        clusters = [{'first_index': i, 'reference_count': 1} for i in range(4)]
        before = qualification.reference_subspace_precision(np.diag(exact), exact, basis,
            clusters, subspace_tolerance=1e-5)
        after = qualification.reference_subspace_precision(np.diag(exact+2**40), exact+2**40, basis,
            clusters, subspace_tolerance=1e-5)
        self.assertEqual(before['clusters'], after['clusters'])
        self.assertEqual(after['status'], 'adequate_estimated_precision')

    def compare(self, values, states, exact, basis, count):
        return qualification.assess_eigenpairs(values, states, exact, basis,
            requested_count=count, energy_tolerance=1e-9,
            subspace_tolerance=1e-7, cluster_tolerance=1e-10)

    def test_wrong_excited_multiplicity_fails_despite_exact_ground_and_zero_residual(self):
        exact = np.array([0., 0., 1., 1., 1., 2., 2., 3.])
        basis = np.eye(8)
        indices = [0, 1, 2, 3, 5, 6]
        values, states = exact[indices], basis[:, indices]
        np.testing.assert_array_equal(np.diag(exact) @ states, states*values)
        result = self.compare(values, states, exact, basis, 6)
        self.assertEqual(result['status'], 'failed')
        self.assertIn('incorrect_lowest_k_energies', [e['kind'] for e in result['errors']])
        self.assertIn('incorrect_eigenspace', [e['kind'] for e in result['errors']])

    def test_unitary_rotations_and_a_cut_degenerate_boundary_are_valid(self):
        exact = np.array([0., 0., 1., 1., 1., 2.])
        basis = np.eye(6, dtype=np.complex128)
        rotation = np.linalg.qr(np.random.default_rng(419).normal(size=(3, 3))+
                                1j*np.random.default_rng(420).normal(size=(3, 3)))[0]
        states = basis.copy()
        states[:, 2:5] = states[:, 2:5] @ rotation
        states[:, 0] *= 1j
        for k in (3, 5, 6):
            with self.subTest(count=k):
                result = self.compare(exact[:k], states[:, :k], exact, basis, k)
                self.assertEqual(result['status'], 'passed')
        result = self.compare(exact[:3], states[:, :3], exact, basis, 3)
        self.assertFalse(result['clusters'][-1]['complete'])
        self.assertEqual(result['clusters'][-1]['reference_count'], 3)

    def test_matching_energies_and_whole_prefix_span_do_not_hide_swapped_states(self):
        exact = np.array([0., 1., 2., 3.])
        basis = np.eye(4)
        result = self.compare(exact[:3], basis[:, [1, 0, 2]], exact, basis, 3)
        self.assertEqual(result['maximum_energy_error'], 0)
        self.assertEqual(result['orthogonality_error'], 0)
        self.assertEqual(result['status'], 'failed')

    def test_short_return_duplicates_and_wrong_cut_cluster_are_rejected(self):
        exact = np.array([0., 1., 1., 1., 2.])
        basis = np.eye(5)
        for values, states in [(exact[:2], basis[:, :2]),
                               (exact[:3], basis[:, [0, 1, 1]]),
                               (exact[:3], basis[:, [0, 1, 4]])]:
            with self.subTest(shape=states.shape):
                self.assertEqual(self.compare(values, states, exact, basis, 3)['status'], 'failed')


class EDQualificationTest(unittest.TestCase):
    def test_large_bandwidth_is_not_mistaken_for_a_dominant_scalar_origin(self):
        case = qualification.make_case('energy_scale', 52000, qubits=8)
        assessment, summary = qualification.run_case_isolated(case)
        self.assertEqual(assessment['status'], 'passed', assessment['errors'])
        self.assertEqual(assessment['eigenpair_comparison']['status'], 'passed')
        self.assertIn(3, assessment['accepted_counts'])
        self.assertFalse(any('native_energy_shift' in row for row in summary['attempts']))

    def test_large_identity_origin_preserves_the_physical_lowest_pairs(self):
        shift, sites = 2**40, 7
        document = qualification._document(sites,
            [(2**i, 1, [(i, 'Z')]) for i in range(sites)]+[(shift, 1, [])])
        result = low.solve_iterative(document, initial_count=12, max_count=12,
            memory_bytes=2**30, solver='default', max_iterations=160, seed=74001)
        rows = np.arange(2**sites)
        diagonal = np.full(len(rows), shift, dtype=np.float64)
        for i in range(sites):
            diagonal += 2**i * (1-2*((rows//2**(sites-i-1)) % 2))
        order = np.argsort(diagonal)
        checked = qualification.assess_eigenpairs(result.energies, result.states,
            diagonal[order], np.eye(len(rows))[:, order], requested_count=12,
            energy_tolerance=1e-8, subspace_tolerance=1e-5, cluster_tolerance=1e-7)
        self.assertEqual(checked['status'], 'passed', checked)
        self.assertTrue(any(row.get('native_energy_shift') == shift for row in result.attempts))

    def test_small_energy_scale_preserves_every_requested_eigenspace(self):
        # Retained counterexample: energy residuals alone previously accepted
        # almost arbitrary excited directions for this 128-dimensional H.
        case = qualification.make_case("energy_scale", 52001, qubits=7)
        original = case["matrix"].copy()
        assessment, summary = qualification.run_case_isolated(case)
        self.assertEqual(assessment["eigenpair_comparison"]["status"], "passed")
        self.assertTrue(any("native_energy_scale" in row for row in summary["attempts"]))
        np.testing.assert_array_equal(case["matrix"], original)
        # A consistent native omission must remain a rejection after scaling.
        case["fault"] = "omit_lowest"
        case["required_counts"] = []
        assessment, _ = qualification.run_case_isolated(case)
        self.assertEqual(assessment["eigenpair_comparison"]["status"], "failed")
        self.assertFalse(assessment["accepted_counts"])

    def check_spectrum(self, exact, *, required=(), forbidden=False):
        document = load(EXAMPLES / "edge-qubits.json")
        model = interpret(document)
        n = model.dimension
        self.assertEqual(n, len(exact))
        for seed in range(4):
            with self.subTest(seed=seed, complex=bool(seed % 2)):
                rng = np.random.default_rng(8099+seed)
                rotation = rng.normal(size=(n, n))
                if seed % 2:
                    rotation = rotation+1j*rng.normal(size=(n, n))
                basis = np.linalg.qr(rotation)[0]
                matrix = (basis*exact) @ basis.conj().T
                worker = qualification.multiprocessing.get_context('spawn').Pool(1)
                try:
                    summary, energies, vectors = worker.apply(_controlled_spectrum_solve,
                        (matrix, float(max(abs(exact))), seed))
                finally:
                    worker.close(); worker.join()
                spectral_window.validate(summary)
                supported = []
                for row in spectral_window.gap_report(summary)["prefixes"]:
                    if not row["subspace_supported"]:
                        continue
                    q = row["q"]
                    supported.append(q)
                    self.assertNotEqual(exact[q-1], exact[q], "A qualified boundary cut an exact multiplet.")
                    np.testing.assert_allclose(energies[:q], exact[:q], atol=1e-6, rtol=0)
                    states = vectors[:, :q]
                    leakage = np.linalg.norm(states-basis[:, :q] @ (basis[:, :q].conj().T @ states), "fro")
                    self.assertLess(leakage, 1e-4)
                    interval = row["gap_interval_estimate"]
                    if interval is not None:
                        truth = float(exact[q]-exact[q-1])
                        self.assertLessEqual(interval[0], truth+1e-12)
                        self.assertGreaterEqual(interval[1]+1e-12, truth)
                self.assertTrue(set(required) <= set(supported), "All-unresolved is not useful recovery.")
                if forbidden:
                    self.assertEqual(supported, [])

    def test_twenty_fold_ground_cluster_grows_past_the_initial_window(self):
        self.check_spectrum(np.r_[np.zeros(20), np.linspace(.5, 5, 236)], required=(20,))

    def test_ground_cluster_larger_than_the_budget_never_becomes_a_smaller_manifold(self):
        self.check_spectrum(np.r_[np.zeros(30), np.linspace(.5, 5, 226)], forbidden=True)

    def test_nested_manifolds_preserve_multiple_possible_boundaries(self):
        self.check_spectrum(np.r_[np.linspace(0, .0001, 3), np.linspace(.001, .002, 5),
            np.linspace(.02, .03, 8), np.linspace(1, 5, 240)], required=(3, 8))

    def test_large_first_gap_does_not_stop_observation_at_one_state(self):
        self.check_spectrum(np.r_[-100., np.linspace(0, .01, 15), np.linspace(1, 5, 240)], required=(1, 8))

    def test_large_excited_multiplet_is_not_an_invented_closing_gap(self):
        self.check_spectrum(np.r_[np.linspace(0, .01, 8), np.ones(32), np.linspace(1.00001, 5, 216)], required=(8,))

    def test_small_energy_units_recover_the_resolvable_ground_space(self):
        # A stopping tolerance is not a physical resolution floor. Changing
        # units does not destroy the well-separated four-dimensional space.
        self.check_spectrum(1e-10*np.r_[np.zeros(4), np.linspace(1, 5, 252)], required=(4,))

    def test_large_energy_origin_does_not_hide_the_missing_resolution(self):
        self.check_spectrum(1e8+np.r_[np.zeros(4), np.linspace(.0001, 1, 252)], forbidden=True)


class GeneratedQualificationTest(unittest.TestCase):
    def test_local_representations_satisfy_exact_algebra_adjoint_and_grading_relations(self):
        import sympy as sp
        from autotqft.lattice.operators import LocalSpace, matrix_equal
        definitions = {}
        for family, sites in [("spin_one", 4), ("qutrit_clock", 4), ("fermion_pairing", 6)]:
            definitions.update(ed_local_controls.make_model(family, 400, sites)[0]["local_spaces"])
        spin, clock, fermion = (LocalSpace(definitions[k]) for k in ["S", "T", "F"])
        x, y, z = (spin.matrix(k) for k in ["Sx", "Sy", "Sz"])
        for a, b, c in [(x, y, z), (y, z, x), (z, x, y)]:
            self.assertTrue(matrix_equal(a*b-b*a, sp.I*c))
            self.assertTrue(matrix_equal(a, a.H))
        self.assertTrue(matrix_equal(x*x+y*y+z*z, 2*sp.eye(3)))
        shift, phase = clock.matrix("X"), clock.matrix("Z")
        omega = -sp.Rational(1, 2)+sp.I*sp.sqrt(3)/2
        for a, name in [(shift, "Xh"), (phase, "Zh")]:
            self.assertTrue(matrix_equal(a**3, sp.eye(3)))
            self.assertTrue(matrix_equal(a.H, clock.matrix(name)))
            self.assertTrue(matrix_equal(a*a.H, sp.eye(3)))
        self.assertTrue(matrix_equal(phase*shift, omega*shift*phase))
        c, cd = fermion.matrix("c"), fermion.matrix("cd")
        self.assertTrue(matrix_equal(cd, c.H))
        self.assertTrue(matrix_equal(c*c, sp.zeros(2)))
        self.assertTrue(matrix_equal(c*cd+cd*c, sp.eye(2)))
        self.assertTrue(matrix_equal(cd*c, fermion.matrix("n")))
        parity = sp.diag(*fermion.parities)
        self.assertTrue(matrix_equal(parity*c+c*parity, sp.zeros(2)))
        # Global CAR, including an intervening three-state even factor and
        # both reference orders, independently qualify the Fock oracle signs.
        for order in [[0, 1, 2], [2, 1, 0]]:
            operators = [ed_local_controls.occupation_matrix(["F", "T", "F"],
                [(1, 1, [(site, "c")], False)], order) for site in (0, 2)]
            for i, a in enumerate(operators):
                for j, b in enumerate(operators):
                    np.testing.assert_allclose(a @ b+b @ a, 0, atol=0)
                    np.testing.assert_allclose(a @ b.conj().T+b.conj().T @ a, np.eye(12) if i == j else 0, atol=0)

    def test_local_spaces_and_fermion_orders_match_independent_complete_actions(self):
        from autotqft.realization.matrix_free import compile_hamiltonian
        for family in qualification.LOCAL_FAMILIES:
            sites = 6 if family in {"fermion_hopping", "fermion_pairing"} else 5 if "mixed" in family or family == "fermion_qutrit" else 4
            for seed in (400, 401):
                with self.subTest(family=family, seed=seed):
                    document, matrix, parameters = ed_local_controls.make_model(family, seed, sites)
                    again = ed_local_controls.make_model(family, seed, sites)
                    np.testing.assert_array_equal(matrix, again[1])
                    self.assertEqual(document, again[0])
                    operator = compile_hamiltonian(document, memory_bytes=2**30)
                    np.testing.assert_allclose(operator @ np.eye(len(matrix)), matrix, atol=2e-13, rtol=0)
                    np.testing.assert_allclose(matrix, matrix.conj().T, atol=1e-14, rtol=0)
                    self.assertEqual(parameters["reference_order"], list(range(sites))[::1 if seed % 2 == 0 else -1])
                    if parameters["fermionic_sites"]:
                        dimensions = parameters["local_dimensions"]
                        assignment = [document["assignment"][f"s{i:02d}"] for i in parameters["reference_order"]]
                        parity = np.ones(1)
                        for kind, dimension in zip(assignment, dimensions):
                            parity = np.kron(parity, [1, -1] if kind == "F" else np.ones(dimension))
                        np.testing.assert_allclose(parity[:, None]*matrix, matrix*parity[None, :], atol=1e-14)
                        self.assertEqual(np.count_nonzero(parity == 1), len(matrix)//2)

    def test_local_reference_detects_wrong_fermion_statistics_and_wrong_spin_matrix(self):
        from autotqft.realization.matrix_free import compile_hamiltonian
        for family, sites in [("fermion_pairing", 6), ("spin_one", 4)]:
            document, matrix, _ = ed_local_controls.make_model(family, 403, sites)
            changed = deepcopy(document)
            if family == "fermion_pairing":
                del changed["local_spaces"]["F"]["parity"]
            else:
                changed["local_spaces"]["S"]["operators"]["Sx"]["matrix"] = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
            operator = compile_hamiltonian(changed, memory_bytes=2**30)
            self.assertGreater(np.linalg.norm(operator @ np.eye(len(matrix))-matrix), .1)

    def test_generated_spin_multiplet_requires_growth_and_all_fermion_sectors_remain(self):
        spin = qualification.make_case("spin_one", 400, sites=5)
        self.assertEqual(spin["required_counts"], [11])
        self.assertEqual(spin["options"]["minimum_count"], 8)
        self.assertGreater(spin["oracle_values"][11]-spin["oracle_values"][10], .01)
        np.testing.assert_allclose(spin["oracle_values"][:11], spin["oracle_values"][0], atol=1e-13)
        fermion = qualification.make_case("fermion_hopping", 400, sites=6)
        self.assertEqual(fermion["dimension"], 64)
        np.testing.assert_allclose(fermion["oracle_values"][:4], fermion["oracle_values"][0], atol=1e-13)
        np.testing.assert_allclose(fermion["oracle_values"][::4], fermion["oracle_values"][3::4], atol=1e-13)

    def test_inaccurate_small_spin_prefix_recovers_a_larger_containing_band(self):
        for seed in (401, 405):
            case = qualification.make_case("spin_one", seed, sites=5)
            result, summary = qualification.run_case_isolated(case)
            self.assertEqual(result["status"], "passed", result["errors"])
            self.assertIn(11, result["accepted_counts"])
            self.assertEqual(result["returned_count"], 16)
            self.assertEqual(summary["window"]["subspace_tolerance"], 1e-5)
            assessment = summary["window"]["search_assessment"]
            self.assertEqual(assessment["complement_prefix_rule"], spectral_window.COMPLEMENT_PREFIX_RULE)
            self.assertGreaterEqual(assessment["checked_prefix_count"], 11)
            self.assertEqual(assessment["complement_search"]["termination"], "retained_probe_reassessment")
            low_energy_run.validate_prefix_evidence(summary)
            # A new scope cannot borrow another frame's probe or silently
            # reinterpret an old archive under the new policy.
            for corruption in ("original", "policy", "threshold"):
                changed = deepcopy(summary)
                if corruption == "original":
                    changed["costs"]["complement_searches"] = []
                elif corruption == "policy":
                    del changed["window"]["search_assessment"]["complement_prefix_rule"]
                else:
                    changed["window"]["search_assessment"]["checked_prefix_count"] += 1
                with self.assertRaises(ValueError):
                    low_energy_run.validate_prefix_evidence(changed)
        # Bind the new policy through the actual writer/reader as well as the
        # scalar validator. Reopening may verify actions, but cannot solve.
        result = low.solve_iterative(case["document"], **case["options"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"archive"
            binding = low_energy_run.save(result, path)
            original = {p.name: p.read_bytes() for p in path.iterdir()}
            with patch.object(low, "solve_iterative", side_effect=AssertionError("no solve on read")), \
                 patch.object(low.slepc_solver, "solve", side_effect=AssertionError("no native solve on read")):
                reopened, _ = low_energy_run.reopen(path, expected_manifest_sha256=binding["sha256"], memory_bytes=2**30)
            self.assertEqual(reopened.summary(), result.summary())
            self.assertEqual(original, {p.name: p.read_bytes() for p in path.iterdir()})
            self.assertTrue(spectral_window.gap_report(reopened.summary())["prefixes"][10]["subspace_supported"])

    def test_precision_recovery_preserves_unavailable_coverage_and_growth_allocation(self):
        case = qualification.make_case("spin_one", 401, sites=5)
        original = low.iterative_storage_estimate
        def limited(model, count, **options):
            estimate = original(model, count, **options)
            if count > 16:
                estimate["estimated_peak_bytes"] = case["options"]["memory_bytes"]+1
            return estimate
        with patch.object(low, "iterative_storage_estimate", side_effect=limited), \
             patch.object(spectral_window, "reassess_polynomial", return_value=None):
            result = low.solve_iterative(case["document"], **case["options"])
        summary = result.summary()
        # The original physical input and unavailable larger allocation stay
        # unchanged. Tighter same-window work recovers fine prefixes, but the
        # disabled complement reassessment still prevents the broader claim.
        self.assertEqual(summary['window']['reason'], 'whole_window_and_complement_checked')
        checked = qualification.assess_case(case, result)
        self.assertEqual(checked['errors'], [{'kind': 'useful_recovery_missing', 'counts': [11]}])
        self.assertEqual(checked['eigenpair_comparison']['status'], 'passed')
        self.assertTrue(checked['accepted_counts'])
        self.assertNotIn(11, checked['accepted_counts'])
        self.assertEqual(summary['quality']['prefix_precision']['checks'][10]['status'], 'passed')
        self.assertFalse(checked['gap_report']['prefixes'][10]['subspace_supported'])
        self.assertLessEqual(len(result.energies), 16)
        self.assertTrue(any(a.get('absolute_residual_target') for a in result.attempts))
        self.assertTrue(any(r["evidence"]["spectral_candidate"] for r in summary["quality"]["stability"]["observed_prefixes"]))
        low_energy_run.validate_prefix_evidence(summary)

    def test_local_size_coordinate_is_explicit_and_invalid_scope_leaves_no_output(self):
        with self.assertRaises(ValueError):
            qualification.make_case("spin_one", 400, 6, sites=4)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/"run"
            for keywords in [dict(qubits=[6], sites=[4]), dict(sites=[3]), dict(qubits=[6])]:
                with self.assertRaises(ValueError):
                    qualification.campaign(path, families=["spin_one"], seeds=[400], **keywords)
                self.assertFalse(path.exists())

    def test_local_campaign_retains_site_dimensions_and_real_action_evidence(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            path = Path(root)/"run"
            result = qualification.campaign(path, families=["fermion_hopping"], seeds=[400], sites=[6])
            self.assertEqual(result["status"], "passed", result)
            record = json.loads((path/"fermion_hopping-l6-s400.json").read_text())
            self.assertEqual(record["parameters"]["local_dimensions"], [2]*6)
            self.assertLess(record["independent_action_check"]["maximum_absolute_error"], 1e-13)
            self.assertNotIn("qubits", record)
            self.assertEqual(json.loads((path/"plan.json").read_text())["sites"], [6])

    def test_generator_reproduces_full_inputs_and_varies_structures(self):
        hashes = set()
        for family in qualification.FAMILIES:
            first = qualification.make_case(family, 13, 6)
            again = qualification.make_case(family, 13, 6)
            self.assertEqual(first["matrix_sha256"], again["matrix_sha256"])
            self.assertEqual(first["document"], again["document"])
            hashes.add(first["matrix_sha256"])
        self.assertEqual(len(hashes), len(qualification.FAMILIES))

    def test_random_local_models_match_independent_complete_kronecker_actions(self):
        from autotqft.realization.matrix_free import compile_hamiltonian
        for family in qualification.PAULI_FAMILIES:
            for seed in (0, 1):
                case = qualification.make_case(family, seed, 6)
                operator = compile_hamiltonian(case["document"], memory_bytes=2**30)
                np.testing.assert_allclose(operator @ np.eye(64), case["matrix"], atol=1e-13, rtol=0)

    def test_biased_generic_subspace_keeps_energies_but_cannot_claim_state_accuracy(self):
        case = qualification.make_case("closing_gap", 1, 7, fault="biased_boundary")
        # Bias only the default method, then separately bias both methods.
        # The full Hamiltonian, rotation and original science tolerance stay fixed.
        result, summary = qualification.run_case_isolated(case)
        self.assertEqual(result['errors'], [])
        self.assertTrue(result['gap_report']['prefixes'][1]['subspace_supported'])
        self.assertEqual(result['eigenpair_comparison']['status'], 'passed')
        case['fault'] = 'biased_all_methods'
        result, summary = qualification.run_case_isolated(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        rows = result["gap_report"]["prefixes"]
        self.assertTrue(rows[1]["spectral_prefix_supported"])
        self.assertFalse(rows[1]["subspace_supported"])
        self.assertTrue(rows[2]["subspace_supported"])
        self.assertGreater(summary["quality"]["prefix_precision"]["checks"][1]["leakage_frobenius_estimate"], 1e-5)
        low_energy_run.validate_prefix_evidence(summary)
        corrupted = deepcopy(summary)
        corrupted["quality"]["prefix_precision"]["checks"][1]["status"] = "passed"
        with self.assertRaisesRegex(ValueError, "Subspace precision"):
            low_energy_run.validate_prefix_evidence(corrupted)
        corrupted = deepcopy(summary)
        corrupted["quality"]["stability"]["observed_prefixes"][1]["evidence"]["spectral_candidate"] = False
        with self.assertRaisesRegex(ValueError, "separate spectrum"):
            low_energy_run.validate_prefix_evidence(corrupted)

    def test_omitting_the_same_lowest_state_is_challenged_across_generated_models(self):
        for seed in (0, 1):
            case = qualification.make_case("degenerate", seed, 7, fault="omit_lowest")
            result, _ = qualification.run_case_isolated(case)
            self.assertEqual(result["status"], "passed", result["errors"])
            self.assertFalse(result["accepted_counts"])
            # Seed 1 ends inside a larger exact cluster: shifting its columns
            # still gives valid lowest-k directions, but cannot identify the
            # whole ground manifold. Seed 0 actually crosses that boundary.
            self.assertEqual(result['eigenpair_comparison']['status'], 'failed' if seed == 0 else 'passed')
            self.assertEqual(result['eigenpair_comparison']['requested_count'], result['returned_count'])

    def test_campaign_retains_wrong_whole_frames_even_when_the_policy_rejects_them(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            path = Path(root)/'run'
            report = qualification.campaign(path, families=['degenerate'], seeds=[0], qubits=[7], fault='omit_lowest')
            self.assertEqual(report['status'], 'failed')
            self.assertEqual(report['claim_checks_status'], 'passed')
            self.assertEqual(report['whole_request_counts'], {'failed': 1})
            stem = 'degenerate-q7-s0'
            record = json.loads((path/(stem+'.json')).read_text())
            summary = json.loads((path/(stem+'.summary.json')).read_text())
            states = np.load(path/(stem+'.states.npz'))
            oracle = np.load(path/(stem+'.oracle.npz'))
            self.assertEqual(states['states'].shape[1], record['returned_count'])
            np.testing.assert_array_equal(states['energies'], summary['energies'])
            self.assertGreater(np.max(np.abs(states['energies']-oracle['energies'][:record['returned_count']])), 1e-3)

    def test_allocation_limit_reassesses_the_same_frame_before_another_probe(self):
        case = qualification.make_case('first_gap', 51001, 7)
        record, summary = qualification.run_case_isolated(case)
        self.assertEqual(record['status'], 'passed', record['errors'])
        self.assertIn(1, record['accepted_counts'])
        self.assertEqual(len(summary['costs']['complement_searches']), 1)
        self.assertEqual(summary['window']['search_assessment']['complement_search']['termination'],
                         'retained_probe_reassessment')
        low_energy_run.validate_prefix_evidence(summary)
        # An unavailable reassessment supplies no excuse to suppress another
        # independent probe, or to invent the smaller boundary's evidence.
        worker = qualification.multiprocessing.get_context('spawn').Pool(1)
        try:
            rejected, fallback = worker.apply(_without_reassessment, (case,))
        finally:
            worker.close(); worker.join()
        self.assertEqual(len(fallback['costs']['complement_searches']), 2)
        self.assertFalse(rejected['accepted_counts'])
        low_energy_run.validate_prefix_evidence(fallback)

    def test_counted_physical_models_use_the_same_independent_oracle_checks(self):
        case = qualification.make_case("local_fields", 2, 8, count_physical=True)
        result, summary = qualification.run_case_isolated(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertTrue(result["accepted_counts"])
        self.assertTrue(summary["quality"]["interval_count_evidence"]["intervals"])
        synthetic = qualification.make_case("degenerate", 0, 7, count_physical=True)
        self.assertEqual(synthetic["options"]["count_max_sectors"], 0)

    def test_small_exact_count_cannot_stop_the_declared_broader_observation(self):
        case = qualification.make_case("ising_disorder", 2, 7, count_physical=True)
        result, summary = qualification.run_case_isolated(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertTrue({2, 4, 8} <= set(result["accepted_counts"]))
        self.assertGreaterEqual(summary["window"]["search_assessment"]["checked_prefix_count"], 8)
        self.assertEqual(summary["quality"]["interval_count_evidence"]["intervals"][0]["count"], 2)
        changed = deepcopy(summary)
        changed["window"]["counted_minimum_count"] = 1
        with self.assertRaises(ValueError):
            low_energy_run.validate_prefix_evidence(changed)

    def test_last_coarse_window_recovers_a_comparison_before_the_method_ceiling(self):
        case = qualification.make_case("first_gap", 100, 6)
        result, summary = qualification.run_case_isolated(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertIn(1, result["accepted_counts"])
        self.assertEqual(result["returned_count"], case["options"]["max_count"])
        self.assertTrue(any(a["requested_count"] == 4 for a in summary["attempts"]))
        self.assertTrue(all(a["method"].startswith("slepc.") for a in summary["attempts"]))
        self.assertTrue(all(a["requested_count"] <= 6 for a in summary["attempts"]))
        self.assertEqual(summary["window"]["search_assessment"]["status"], "partially_checked")
        self.assertFalse(summary["window"]["search_assessment"]["whole_observation_window_checked"])
        low_energy_run.validate_prefix_evidence(summary)

    def test_counted_initial_jump_reserves_comparison_for_the_broader_observation(self):
        case = qualification.make_case("ising_disorder", 203, 6, count_physical=True)
        result, summary = qualification.run_case_isolated(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertTrue({2, 4} <= set(result["accepted_counts"]))
        self.assertEqual(summary["window"]["initial_allocation"]["effective_count"], 4)
        self.assertEqual(summary["window"]["initial_allocation"]["reason"], "exact_count_with_reserved_comparison_width")
        self.assertEqual(result["returned_count"], 6)
        self.assertTrue(all(a["requested_count"] <= case["options"]["max_count"] for a in summary["attempts"]))
        low_energy_run.validate_prefix_evidence(summary)

    def test_arithmetic_floor_and_explicit_precision_allocation_are_separate_controls(self):
        fixed = qualification.make_case("energy_scale", 0, 7)
        self.assertEqual(fixed["options"]["tolerance"], 1e-8)
        self.assertEqual(fixed["recovery_expectation"]["status"], "reference_does_not_meet_requested_pair_accuracy")
        allocated = qualification.make_case("energy_scale", 0, 7, precision_policy="arithmetic_floor")
        self.assertEqual(fixed["matrix_sha256"], allocated["matrix_sha256"])
        self.assertEqual(allocated["recovery_expectation"]["status"], "required")
        self.assertEqual(allocated["options"]["subspace_tolerance"], fixed["options"]["subspace_tolerance"])
        result, _ = qualification.run_case_isolated(allocated)
        self.assertEqual(result["status"], "passed", result["errors"])

    def test_campaign_retains_failures_and_completes_the_declared_denominator(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            output = Path(root)/"campaign"
            with patch.object(qualification, "run_case_isolated", side_effect=[ValueError("injected failure"),
                    ({"status": "passed", "errors": [], "eigenpair_comparison": {"status": "passed"}}, {})]):
                result = qualification.campaign(output, families=["closing_gap"], seeds=iter([0, 1]), qubits=[6])
            self.assertEqual(result["planned"], 2)
            self.assertEqual(result["completed"], 2)
            self.assertEqual([r["status"] for r in result["cases"]], ["failed", "passed"])
            self.assertTrue((output/"closing_gap-q6-s0.oracle.npz").exists())
            failed = json.loads((output/"closing_gap-q6-s0.json").read_text())
            self.assertEqual(failed["options"]["tolerance"], 1e-8)
            self.assertTrue(failed["matrix_sha256"])
            self.assertIn("required_counts", failed)
            self.assertEqual(json.loads((output/"plan.json").read_text())["seeds"], [0, 1])
            with self.assertRaises(FileExistsError):
                qualification.campaign(output, families=["closing_gap"], seeds=[0], qubits=[6])

    def test_comparison_rejects_partial_loss_beyond_the_initial_required_counts(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            before, after = Path(root)/"before", Path(root)/"after"
            for path, accepted, errors in [(before, [2, 3, 4], [{"kind": "inaccurate_accepted_subspace", "q": 2}]),
                                          (after, [3], [])]:
                record = {"status": "failed" if errors else "passed", "errors": errors,
                          "eigenpair_comparison": {"status": "passed"},
                          "accepted_counts": accepted, "required_counts": [],
                          "solve_costs": {"total_seconds": 1.}}
                with patch.object(qualification, "run_case_isolated", return_value=(record, {})):
                    qualification.campaign(path, families=["closing_gap"], seeds=[0], qubits=[6])
            result = qualification.compare_campaigns(before, after)
            self.assertEqual(result["status"], "regression_observed")
            self.assertFalse(result["eligible_for_disjoint_validation"])
            self.assertEqual(result["regressions"], [{"id": "closing_gap-q6-s0",
                "reason": "previously_correct_subspaces_lost", "counts": [4]}])

    def test_comparison_cannot_call_changed_accuracy_or_all_unresolved_a_repair(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            before, after = Path(root)/"before", Path(root)/"after"
            for path, status in [(before, "failed"), (after, "passed")]:
                record = {"status": status, "errors": [{"kind": "inaccurate_accepted_subspace", "q": 2}] if status == "failed" else [],
                          "eigenpair_comparison": {"status": "passed"},
                          "accepted_counts": [2, 3] if status == "failed" else [3], "required_counts": [],
                          "solve_costs": {"total_seconds": 1.}}
                with patch.object(qualification, "run_case_isolated", return_value=(record, {})):
                    qualification.campaign(path, families=["closing_gap"], seeds=[0], qubits=[6])
            comparison = qualification.compare_campaigns(before, after)
            self.assertTrue(comparison["eligible_for_disjoint_validation"])
            self.assertEqual(comparison["repaired_cases"], ["closing_gap-q6-s0"])
            path = after/"closing_gap-q6-s0.json"
            changed = json.loads(path.read_text())
            original = deepcopy(changed)
            changed['options']['representation'] = 'sparse'
            path.write_text(json.dumps(changed))
            self.assertEqual(qualification.compare_campaigns(before, after)['status'], 'comparison_scope_changed')
            matched = qualification.compare_campaigns(before, after, compare_representations=True)
            self.assertEqual(matched['status'], 'no_regression_observed')
            self.assertEqual(matched['representation_changes'],
                             [{'id': 'closing_gap-q6-s0', 'before': 'matrix_free', 'after': 'sparse'}])
            changed['options']['tolerance'] *= 2
            path.write_text(json.dumps(changed))
            self.assertEqual(qualification.compare_campaigns(before, after, compare_representations=True)['status'],
                             'comparison_scope_changed')
            changed = deepcopy(original)
            changed["fault"] = "omit_lowest"
            path.write_text(json.dumps(changed))
            comparison = qualification.compare_campaigns(before, after)
            self.assertEqual(comparison["status"], "comparison_scope_changed")
            changed = original
            changed["accepted_counts"] = []
            path.write_text(json.dumps(changed))
            comparison = qualification.compare_campaigns(before, after)
            self.assertFalse(comparison["eligible_for_disjoint_validation"])
            self.assertEqual(comparison["regressions"][0]["reason"], "all_previously_correct_subspaces_lost")
            changed["options"]["tolerance"] *= 2
            path.write_text(json.dumps(changed))
            comparison = qualification.compare_campaigns(before, after)
            self.assertEqual(comparison["status"], "comparison_scope_changed")
            self.assertFalse(comparison["eligible_for_disjoint_validation"])

    def test_whole_request_regression_cannot_hide_behind_unchanged_supported_prefixes(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            before, after = Path(root)/'before', Path(root)/'after'
            for path, status in ((before, 'passed'), (after, 'failed')):
                record = {'status': 'passed', 'errors': [], 'accepted_counts': [3],
                    'eigenpair_comparison': {'status': status, 'requested_count': 6},
                    'solve_costs': {'total_seconds': 1.}}
                with patch.object(qualification, 'run_case_isolated', return_value=(record, {})):
                    qualification.campaign(path, families=['closing_gap'], seeds=[0], qubits=[6])
            comparison = qualification.compare_campaigns(before, after)
            self.assertFalse(comparison['eligible_for_disjoint_validation'])
            self.assertEqual(comparison['regressions'][0]['reason'], 'whole_request_correctness_lost')


if __name__ == "__main__":
    unittest.main()
