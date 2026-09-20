"""Independent complete spin spectra and adversarial reference-count controls."""

from fractions import Fraction
import itertools
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.realization import majorana_reference as mr
from autotqft.realization.dense_reference import ReferenceUnavailable


from autotqft.realization.ed_bond_qualification import GRAPHS, terms_for_graph, spin_matrix


def direct_pfaffian(a):
    # Independent definition by all perfect matchings, only for small controls.
    n = len(a)
    if not n:
        return 1
    result = 0
    for j in range(1, n):
        keep = [i for i in range(1, n) if i != j]
        result += (-1)**(j+1)*int(a[0][j])*direct_pfaffian([[a[i][k] for k in keep] for i in keep])
    return result


def reference_spectrum(plan, *, wrong_parity=False):
    energies = []
    for sector in range(plan['total_sectors']):
        a, denominator, physical_parity = mr.sector_matrix(plan, sector)
        pf, rank = mr.pfaffian_rank(a)
        one = linalg.eigvalsh(1j*a)[plan['modes']:]/denominator
        parity = 0 if rank < plan['n'] else int(physical_parity*(1 if pf > 0 else -1) < 0)
        parity ^= wrong_parity
        for bits in itertools.product((0,1), repeat=plan['modes']):
            if sum(bits) % 2 == parity:
                energies.append(float(plan['shift']) + sum((2*b-1)*e for b, e in zip(bits, one)))
    return np.sort(energies)


class MajoranaReferenceTest(unittest.TestCase):
    def test_tiny_resolved_splitting_does_not_force_an_unqualified_oracle_vector(self):
        from autotqft.realization.ed_bond_qualification import make_case
        from autotqft.realization.ed_qualification import run_case
        case = make_case('triangular_prism',903,'none')
        self.assertEqual(case['oracle_energy_ground_count'],1)
        self.assertFalse(case['oracle_subspace_allocation'][0]['qualified'])
        self.assertEqual(case['required_counts'],[2])
        record,summary = run_case(case)
        self.assertEqual(record['status'],'passed')
        self.assertIn(2,record['accepted_counts'])
        self.assertNotIn(1,record['accepted_counts'])
        self.assertEqual(summary['quality']['prefix_precision']['checks'][0]['status'],'unresolved')

    def test_complete_spin_spectra_under_axis_sign_and_node_changes(self):
        detected = 0
        for graph in GRAPHS:
            for seed in range(3):
                with self.subTest(graph=graph, seed=seed):
                    terms, n = terms_for_graph(graph, seed)
                    plan = mr.reference_plan(terms, n)
                    exact = linalg.eigvalsh(spin_matrix(terms, n))
                    values = reference_spectrum(plan)
                    self.assertEqual(len(values), 1 << n)
                    self.assertEqual(plan['total_sectors']*plan['sector_multiplicity'], 1 << n)
                    np.testing.assert_allclose(values, exact, atol=2e-12, rtol=1e-12)
                    detected += not np.allclose(reference_spectrum(plan, wrong_parity=True), exact, atol=1e-8, rtol=1e-8)
        self.assertGreaterEqual(detected, 10)

    def test_fraction_free_pfaffian_and_rank_with_pivoting(self):
        rng = np.random.default_rng(805)
        for n in (2,4,6,8,10):
            for seed in range(12):
                a = rng.integers(-4, 5, (n,n))
                a = a-a.T
                if seed % 3 == 0:
                    a[0,1] = a[1,0] = 0
                if seed % 4 == 0:
                    a[-2:,:] = 0
                    a[:,-2:] = 0
                pf, rank = mr.pfaffian_rank(a)
                self.assertEqual(pf, direct_pfaffian(a))
                self.assertEqual(rank, np.linalg.matrix_rank(a, tol=1e-9))

    def test_complete_exact_interval_bounds_with_inaccurate_coordinates(self):
        rng = np.random.default_rng(806)
        for n in (4,6,10):
            for perturbation in (0., 1e-5, .01):
                a = rng.integers(-5, 6, (n,n), dtype=np.int64)
                a = a-a.T
                exact, q = linalg.eigh(1j*a)
                q += perturbation*rng.normal(size=q.shape)
                bounds = mr.eigenvalue_intervals(a, q)
                self.assertEqual(len(bounds), n)
                for value, (lo, hi) in zip(exact, bounds):
                    self.assertLessEqual(float(lo)-1e-11, value)
                    self.assertGreaterEqual(float(hi)+1e-11, value)
        with self.assertRaises(ReferenceUnavailable):
            mr.eigenvalue_intervals(np.zeros((4,4), dtype=np.int64), np.zeros((4,4), dtype=complex))

    def test_parity_order_statistics_complete_enumeration_and_duplicates(self):
        rng = np.random.default_rng(807)
        for m in range(1,11):
            weights = list(map(int, rng.integers(0, 8, m)))
            for parity in (0,1):
                full = sorted(sum(w*b for w, b in zip(weights, bits))
                              for bits in itertools.product((0,1), repeat=m) if sum(bits) % 2 == parity)
                for count in (1,3,len(full),len(full)+1):
                    self.assertEqual(mr.parity_prefix(weights, parity, count), full[:count])

    def test_physical_interval_counts_with_all_remainder_terms(self):
        for graph in GRAPHS:
            terms, n = terms_for_graph(graph, 809)
            terms[0,0] = Fraction(-11,7)
            terms[1,0] = Fraction(1,1000)
            terms[0,7] = Fraction(-1,2000)
            plan = mr.reference_plan(terms, n)
            self.assertEqual(plan['perturbation_norm'], Fraction(3,2000))
            exact = linalg.eigvalsh(spin_matrix(terms,n))
            result = mr.count_plan(plan, requested_count=(1 << n)-1, max_sectors=plan['total_sectors'], memory_bytes=2**29)
            self.assertEqual(result['status'], 'counted_reference')
            self.assertGreater(len(result['intervals']), 0)
            for row in result['intervals']:
                q = row['count']
                lo = float(Fraction(*row['inside_upper_bound']['rational']))
                hi = float(Fraction(*row['outside_lower_bound']['rational']))
                self.assertLessEqual(exact[q-1], lo+1e-11)
                self.assertGreaterEqual(exact[q], hi-1e-11)
                self.assertEqual(np.count_nonzero(exact < (lo+hi)/2), q)

    def test_zero_modes_and_degenerate_intervals_never_split_multiplicity(self):
        terms, n = terms_for_graph('bipartite_six', 810, equal=True)
        plan = mr.reference_plan(terms,n)
        exact = linalg.eigvalsh(spin_matrix(terms,n))
        np.testing.assert_allclose(reference_spectrum(plan), exact, atol=1e-12)
        result = mr.count_plan(plan, requested_count=63, max_sectors=16, memory_bytes=2**29)
        self.assertGreater(result['zero_mode_sectors'], 0)
        for row in result['intervals']:
            self.assertGreater(exact[row['count']]-exact[row['count']-1], 1e-6)

    def test_declared_count_scope_does_not_claim_uncomputed_higher_boundaries(self):
        terms, n = terms_for_graph('cube', 811)
        plan = mr.reference_plan(terms,n)
        small = mr.count_plan(plan, requested_count=3, max_sectors=32, memory_bytes=2**29)
        full = mr.count_plan(plan, requested_count=255, max_sectors=32, memory_bytes=2**29)
        self.assertEqual(small['intervals'], [r for r in full['intervals'] if r['count'] <= 3])
        self.assertEqual(small['counted_physical_states'], 256)
        complete = mr.count_plan(plan, requested_count=256, max_sectors=32, memory_bytes=2**29)
        self.assertEqual(complete['intervals'], full['intervals'])
        self.assertEqual(complete['order_statistics'], 256)

    def test_budget_cuts_and_bad_coordinates_never_leave_positive_evidence(self):
        terms, n = terms_for_graph('cube', 812)
        plan = mr.reference_plan(terms,n)
        for allocation in ({'max_sectors':31,'memory_bytes':2**29},):
            result = mr.count_plan(plan, requested_count=8, **allocation)
            self.assertEqual(result['status'], 'unavailable')
            self.assertEqual(result['intervals'], [])
            self.assertEqual(result['counted_sectors'], 0)
        small = mr.count_plan(plan, requested_count=8, max_sectors=32, memory_bytes=1)
        ordinary = mr.count_plan(plan, requested_count=8, max_sectors=32, memory_bytes=2**29)
        self.assertEqual(small['intervals'], ordinary['intervals'])
        self.assertEqual(small['counted_physical_states'], ordinary['counted_physical_states'])
        with patch.object(mr.linalg, 'eigh', return_value=(np.zeros(n),np.zeros((n,n),complex))):
            result = mr.count_plan(plan, requested_count=8, max_sectors=32, memory_bytes=2**29)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(result['intervals'], [])

    def test_unsupported_bond_graphs_are_not_silently_reduced(self):
        terms, n = terms_for_graph('cube', 814)
        missing = dict(terms)
        missing.pop(next(iter(missing)))
        parallel = dict(terms)
        x, z = next(iter(terms))
        support = x | z
        parallel[support,0] = Fraction(1,10000)
        if (support,0) in terms:
            parallel[0,support] = Fraction(1,10000)
        disconnected = dict(terms)
        disconnected.update({(x << n,z << n):c for (x,z),c in terms.items()})
        for candidate, sites in ((missing,n),(parallel,n),(disconnected,2*n)):
            with self.assertRaises(ReferenceUnavailable):
                mr.reference_plan(candidate,sites)

    def test_progress_failure_is_visible_and_observer_has_no_scientific_effect(self):
        terms, n = terms_for_graph('tetrahedron',815)
        plan = mr.reference_plan(terms,n)
        events = []
        def broken(event):
            raise RuntimeError('observer-only control')
        options = dict(requested_count=8,max_sectors=8,memory_bytes=2**29)
        ordinary = mr.count_plan(plan, observer=events.append, **options)
        faulty = mr.count_plan(plan, observer=broken, **options)
        self.assertEqual(ordinary['intervals'], faulty['intervals'])
        self.assertEqual(events[0]['phase'], 'majorana_count_start')
        self.assertEqual(events[-2]['completed'], 8)
        self.assertEqual(events[-1]['phase'], 'majorana_count_return')
        with patch.object(mr.linalg,'eigh',side_effect=RuntimeError('fake solver failure')):
            with self.assertRaises(RuntimeError):
                mr.count_plan(plan, observer=events.append, **options)
        self.assertEqual(events[-1]['phase'], 'majorana_count_failure')

    def test_reopening_rejects_lost_parity_or_prefix_accounting(self):
        from copy import deepcopy
        from autotqft.realization.low_energy_run import validate_interval_counts
        terms, n = terms_for_graph('cube',816)
        counts = mr.count_plan(mr.reference_plan(terms,n), requested_count=8, max_sectors=32, memory_bytes=2**29)
        counts.update(frame_conflict=False,frame_checks=[])
        summary = {'dimension':2**n,'quality':{'status':'failed_returned_pair_checks','interval_count_evidence':counts}}
        self.assertEqual(validate_interval_counts(summary), {})
        for key, value in (('counted_physical_states',128),('total_sectors',16),('sector_multiplicity',16),
                           ('parity_projection','unprojected'),('order_statistics',8),('rounding_bits',20),
                           ('eigensolver_data_consumed',False),('physical_eigensolver_data_consumed',True),
                           ('zero_mode_sectors',33),('requested_count',1)):
            forged = deepcopy(summary)
            forged['quality']['interval_count_evidence'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_interval_counts(forged)


if __name__ == '__main__':
    unittest.main()
