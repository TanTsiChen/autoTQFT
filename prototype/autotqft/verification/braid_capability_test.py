"""Scientific and adversarial controls for the scoped computational rules."""
from copy import deepcopy
import unittest

from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.search.braid_capability import explore
from autotqft.verification.braid_capability import verify, triple_from_fusion_data
from autotqft.verification.joint_control import joint_lie_span


def diagonal(k, values):
    return [[values[i] if i == j else k.zero for j in range(len(values))] for i in range(len(values))]


def presentation(k, a, f, q):
    b = k.mm(k.mm(f, a), k.inverse(f))
    return {'conductor': k.n, 'generators': [k.encode_matrix(a), k.encode_matrix(b)], 'gram': k.encode_matrix(q)}


def fibonacci():
    k = Cyclotomic(10)
    phi = k.one+k.power(k.w, 2)+k.power(k.w, -2)
    inverse_phi = k.inv(phi)
    f = [[inverse_phi, inverse_phi], [k.one, -inverse_phi]]
    return presentation(k, diagonal(k, [k.power(k.w, 6), k.power(k.w, 3)]), f,
                        diagonal(k, [phi, k.one]))


def ising():
    k = Cyclotomic(16)
    h = k.inv(k.power(k.w, 2)+k.power(k.w, -2))
    return presentation(k, diagonal(k, [k.power(k.w, 15), k.power(k.w, 3)]),
                        [[h, h], [h, -h]], k.eye(2))


def rank26():
    # Selected exact F block of the verified rank-26 construction, with the
    # same retained algebraic basis as the 9 November research calculation.
    k = Cyclotomic(24)
    f = k.matrix([
        [['0','1','-1/2','0','-1/2','0','1/2','0'], ['0','1/2','-1/2','1/2','-1/2','0','0','-1/2'], ['1/2','0','-1/2','1','-3/2','2','-1','1']],
        [['1','1','-1','-1','1','-2','0','2'], ['0','-1','0','0','1','0','0','0'], ['-1','0','0','0','2','-1','1','-1']],
        [['-3/2','5/2','0','-3','3','0','-5/2','3/2'], ['0','1/2','1/2','-1/2','-1','-1/2','1/2','1/2'], ['1','0','1/2','-1/2','-3/2','1/2','-1/2','3/2']]])
    qs = [k.decode(x) for x in [['1'], ['-1/2','1','1','1','0','-1','-1/2'], ['4','1','4','1','0','0','-2','-1']]]
    return presentation(k, diagonal(k, [k.power(k.w, e) for e in (21, 8, 3)]), f, diagonal(k, qs))


def tensor(k, a, b):
    return [[k.mul(a[i][j], b[s][t]) for j in range(len(a)) for t in range(len(b))]
            for i in range(len(a)) for s in range(len(b))]


class DensityAndFiniteImageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rank26, cls.fib, cls.ising = rank26(), fibonacci(), ising()
        cls.cert3 = explore(cls.rank26, max_projective_elements=32)['certificate']
        cls.cert2 = explore(cls.fib, max_projective_elements=32)['certificate']
        cls.finite = explore(cls.ising, max_projective_elements=32)['certificate']

    def test_rank26_and_fibonacci_density_is_not_register_universality(self):
        for rep, cert, d in ((self.rank26, self.cert3, 3), (self.fib, self.cert2, 2)):
            with self.subTest(d=d):
                r = verify(rep, cert).document
                self.assertEqual(r['status'], 'proved', r)
                self.assertEqual(r['connected_closure'], f'SU({d})')
                self.assertEqual(r['category_universality'], 'unresolved')
                self.assertIn('uniform action in every external fusion sector', r['remaining_for_category_universality'])

    def test_ising_projective_group_closure_is_verified_in_full(self):
        r = verify(self.ising, self.finite).document
        self.assertEqual(r['status'], 'proved', r)
        self.assertEqual(r['projective_group_order'], 24)
        self.assertEqual(r['category_universality'], 'unresolved')
        bad = deepcopy(self.finite)
        bad['witness']['representative_words'].pop()
        self.assertEqual(verify(self.ising, bad).document['status'], 'rejected_certificate')

    def test_capped_search_is_unknown_and_not_a_negative(self):
        result = explore(self.ising, max_projective_elements=3)
        self.assertIsNone(result['certificate'])
        self.assertEqual(result['assessment']['status'], 'unresolved')

    def test_failed_observer_cannot_change_the_mathematical_result(self):
        def broken(_):
            raise RuntimeError('diagnostic sink unavailable')
        self.assertEqual(explore(self.fib, progress=broken), explore(self.fib))

    def test_false_infinite_order_witness_is_rejected(self):
        bad = deepcopy(self.cert3)
        bad['witness']['infinite_order_word'] = []
        self.assertEqual(verify(self.rank26, bad).document['status'], 'rejected_certificate')
        bad['witness']['infinite_order_word'] = [3]
        self.assertEqual(verify(self.rank26, bad).document['status'], 'rejected_certificate')

    def test_wrong_metric_corrupted_braid_and_float_coordinates_are_rejected(self):
        k = Cyclotomic(24)
        bad = deepcopy(self.rank26)
        bad['gram'] = k.encode_matrix(k.eye(3))
        self.assertEqual(verify(bad, self.cert3).document['status'], 'rejected_certificate')
        bad = deepcopy(self.rank26)
        bad['generators'][1][0][0][0] = '1000'
        self.assertEqual(verify(bad, self.cert3).document['status'], 'rejected_certificate')
        for fake in (1.0, 1e-30, True, 'sqrt(2)', 'nan'):
            bad = deepcopy(self.rank26)
            bad['generators'][0][0][0] = [fake]
            self.assertEqual(verify(bad, self.cert3).document['status'], 'rejected_certificate')

    def test_density_survives_nonorthonormal_gauge_change(self):
        k = Cyclotomic(24)
        scale = diagonal(k, [k.one, 2*k.one, 3*k.one])
        scale[0][1] = k.w
        scale[1][2] = k.one
        inv = k.inverse(scale)
        changed = deepcopy(self.rank26)
        changed['generators'] = [k.encode_matrix(k.mm(k.mm(inv, k.matrix(g)), scale)) for g in changed['generators']]
        changed['gram'] = k.encode_matrix(k.mm(k.mm(k.adj(scale), k.matrix(changed['gram'])), scale))
        self.assertEqual(verify(changed, self.cert3).document['status'], 'proved')

    def test_infinite_irreducible_so3_image_is_not_su3(self):
        # Symmetric square of the dense Fibonacci SU(2) representation.
        # It has infinite image and is irreducible, but its closure is SO(3).
        k = Cyclotomic(10)
        embedding = [[k.one,k.zero,k.zero], [k.zero,k.one,k.zero],
                     [k.zero,k.one,k.zero], [k.zero,k.zero,k.one]]
        left = [[k.one,k.zero,k.zero,k.zero], [k.zero,k.one,k.zero,k.zero],
                [k.zero,k.zero,k.zero,k.one]]
        generators = [k.mm(k.mm(left, tensor(k, k.matrix(g), k.matrix(g))), embedding)
                      for g in self.fib['generators']]
        q = k.matrix(self.fib['gram'])
        gram = k.mm(k.mm(k.adj(embedding), tensor(k, q, q)), embedding)
        rep = {'conductor':10, 'generators':[k.encode_matrix(g) for g in generators],
               'gram':k.encode_matrix(gram)}
        cert = deepcopy(self.cert2)
        cert['witness']['spectrum_exponents'] = [2,6,9]
        result = verify(rep, cert).document
        self.assertEqual(result['status'], 'rejected_certificate')
        self.assertIn('SO(3)', result['reason'])
        self.assertEqual(explore(rep, max_projective_elements=8)['assessment']['status'], 'unresolved')

    def test_success_tokens_and_prose_are_not_proofs(self):
        for cert in ({'universal': True, 'proof': 'Theorem: dense'},
                     {'rule': 'local_density', 'witness': {'proved': True}},
                     {'rule': 'encoded_universality', 'witness': {'all_sectors_checked': True}}):
            self.assertNotEqual(verify(self.rank26, cert).document['status'], 'proved')
        r = verify(self.rank26, self.cert3)
        edit = r.document
        edit['category_universality'] = 'proved'
        self.assertEqual(r.document['category_universality'], 'unresolved')

    def test_wrong_spectrum_and_nonunitary_galois_metric_are_rejected(self):
        cert = deepcopy(self.cert3)
        cert['witness']['spectrum_exponents'] = [0, 8, 16]
        self.assertEqual(verify(self.rank26, cert).document['status'], 'rejected_certificate')
        bad = deepcopy(self.rank26)
        bad['gram'][0][0] = ['-1']
        self.assertEqual(verify(bad, self.cert3).document['status'], 'rejected_certificate')

    def test_tensor_gate_universality_has_an_explicit_additional_gate_model(self):
        k = Cyclotomic(10)
        q = k.matrix(self.fib['gram'])
        cz = diagonal(k, [k.one, k.one, k.one, -k.one])
        model = {'operation_model': 'tensor_local_gates', 'local_braids': self.fib,
                 'two_site_gates': {'conductor': 10, 'generators': [k.encode_matrix(cz)],
                                    'gram': k.encode_matrix(tensor(k, q, q))}}
        cert = {'rule': 'universal_tensor_gate_set', 'witness': {
            'local_density': self.cert2['witness'], 'entangling_word': [1],
            'product_left': [['1'], ['1']], 'product_right': [['1'], ['1']]}}
        result = verify(model, cert).document
        self.assertEqual(result['status'], 'proved', result)
        self.assertEqual(result['entangled_output_schmidt_rank'], 2)
        self.assertEqual(result['category_universality'], 'unresolved')
        # Identity and SWAP both preserve product states; neither suffices.
        swap = [[k.one if j == 2*(i % 2)+i//2 else k.zero for j in range(4)] for i in range(4)]
        for gate in (k.eye(4), swap):
            bad = deepcopy(model)
            bad['two_site_gates']['generators'] = [k.encode_matrix(gate)]
            self.assertEqual(verify(bad, cert).document['status'], 'rejected_certificate')
        bad = deepcopy(model)
        bad['operation_model'] = 'braiding_only'
        self.assertEqual(verify(bad, cert).document['status'], 'rejected_certificate')

    def test_local_extraction_keeps_all_multiplicity_indices(self):
        k = Cyclotomic(4)
        # A formal local fixture tests multiplicity accounting, not category validity.
        data = {'conductor': 4, 'labels': ['a', 'e', 'c'], 'anyon': 'a', 'total': 'c',
                'N': [['a','a','e',2], ['e','a','c',2], ['a','e','c',2]],
                'F': {'left_basis': [['e',i,j] for i in range(2) for j in range(2)],
                      'right_basis': [['e',i,j] for i in range(2) for j in range(2)],
                      'matrix': k.encode_matrix(k.eye(4))},
                'R': [{'outcome':'e', 'matrix': k.encode_matrix(k.eye(2))}],
                'gram': k.encode_matrix(k.eye(4))}
        rep = triple_from_fusion_data(data)
        self.assertEqual(len(rep['generators'][0]), 4)
        self.assertEqual(len(rep['basis']), 4)
        data['F']['left_basis'].pop()
        with self.assertRaisesRegex(ValueError, 'every fusion and multiplicity'):
            triple_from_fusion_data(data)


class JointLieCertificateTest(unittest.TestCase):
    def setUp(self):
        self.k = Cyclotomic(1)
        k = self.k
        self.e = [[k.zero, k.one], [k.zero, k.zero]]
        self.f = [[k.zero, k.zero], [k.one, k.zero]]
        self.h = diagonal(k, [k.one, -k.one])

    def data(self, separated):
        k = self.k
        seeds = [[self.e, self.e], [self.f, self.f]]
        actions = seeds+[[self.h, k.scale(self.h, 2*k.one) if separated else self.h]]
        return {'conductor': 1, 'block_dimensions': [2, 2],
                'seeds': [[k.encode_matrix(g) for g in blocks] for blocks in seeds],
                'adjoint_actions': [[k.encode_matrix(g) for g in blocks] for blocks in actions]}

    def test_joint_control_is_not_sectorwise_control(self):
        tied = joint_lie_span(self.data(False), prime=101, root=1)
        self.assertEqual(tied['rank_lower_bound'], 3)
        self.assertEqual(tied['status'], 'inconclusive')
        separate = joint_lie_span(self.data(True), prime=101, root=1)
        self.assertEqual(separate['rank_lower_bound'], 6)
        self.assertEqual(separate['status'], 'proved')
        self.assertEqual(separate['category_universality'], 'unresolved')

    def test_rank_progress_has_a_terminal_and_observer_failure_is_harmless(self):
        events = []
        expected = joint_lie_span(self.data(True), prime=101, root=1, progress=events.append)
        self.assertEqual(events[-1]['stage'], 'joint_lie_rank_complete')
        def broken(_):
            raise RuntimeError('diagnostic sink unavailable')
        self.assertEqual(joint_lie_span(self.data(True), prime=101, root=1, progress=broken), expected)

    def test_bad_prime_missing_block_and_nontraceless_seed_are_rejected(self):
        for p in (1, 4, True):
            with self.assertRaises(ValueError):
                joint_lie_span(self.data(True), prime=p, root=1)
        data = self.data(True)
        data['adjoint_actions'][0].pop()
        with self.assertRaisesRegex(ValueError, 'every declared block'):
            joint_lie_span(data, prime=101, root=1)
        data = self.data(True)
        data['seeds'][0][0][0][0] = ['1']
        with self.assertRaisesRegex(ValueError, 'exactly traceless'):
            joint_lie_span(data, prime=101, root=1)
        data = self.data(True)
        data['seeds'][0][0][0][1] = ['1/101']
        with self.assertRaisesRegex(ValueError, 'denominator'):
            joint_lie_span(data, prime=101, root=1)


if __name__ == '__main__':
    unittest.main()
