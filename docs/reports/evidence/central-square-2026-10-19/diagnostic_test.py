"""Small independent arithmetic/convention controls; no original proof rewrite."""

import copy
import itertools
import unittest

import diagnostic as D
from flint import nmod_mat, nmod_poly
from sympy import Matrix, kronecker_product


class DiagnosticTests(unittest.TestCase):
    def test_specialization_is_exact_and_refuses_bad_denominators(self):
        # (3/5 - 2/7*z) + (4 + 3*z)*d, at z=11, d=19 over F_101.
        raw = [["3/5", "-2/7"], ["4/1", "3/1"]]
        self.assertEqual(D.evaluate(raw, [11, 19], 101),
                         (3*pow(5, -1, 101)-2*pow(7, -1, 101)*11+(4+3*11)*19) % 101)
        with self.assertRaises(ValueError):
            D.evaluate("1/101", [], 101)

    def test_all_factors_of_tensor_crossing_and_row_convention(self):
        p = 101
        f = Matrix([[1, 2, 0], [0, 1, 3], [1, 0, 2]])
        b = Matrix([[1, 0, 2], [0, 3, 0], [0, 1, 1]])
        inverse = f.inv_mod(p)
        expected = []
        for i in range(3):
            row = []
            for j in range(3):
                row.append(sum(f[i, a]*b[a, c]*inverse[c, d]*b[d, e]*f[e, j]
                               for a, c, d, e in itertools.product(range(3), repeat=4)) % p)
            expected.append(list(map(int, row)))
        F = nmod_mat([list(map(int, row)) for row in f.tolist()], p)
        B = nmod_mat([list(map(int, row)) for row in b.tolist()], p)
        result = D.square_crossing(F, B)
        self.assertEqual(result, nmod_mat(expected, p))
        self.assertNotEqual(result, F*B*F*B*F)  # Missing inverse.
        self.assertNotEqual(result, F.transpose()*B*F.inv()*B*F)

    def test_place_checks_relations_separability_and_all_coordinate_denominators(self):
        home = {"fields": [{"polynomial": ["-2/1", "0/1", "1/1"]},
                           {"polynomial": [["-4/1"], ["0/1"], ["1/1"]]}],
                "values": [[{}, [["1/2", "2/3"], ["2/1"]]]]}
        D.check_place(home, 7, [3, 2], 3)
        with self.assertRaises(AssertionError):
            D.check_place(home, 7, [2, 2], 3)
        with self.assertRaises(AssertionError):
            D.check_place(home, 7, [3, 2], 2)
        singular = copy.deepcopy(home)
        singular["fields"][0]["polynomial"] = ["9/1", "-6/1", "1/1"]
        with self.assertRaises(AssertionError):
            D.check_place(singular, 7, [3, 2], 3)
        bad = copy.deepcopy(home)
        bad["values"][0][1] = [["1/7"]]
        with self.assertRaises(ValueError):
            D.check_place(bad, 7, [3, 2], 3)

    def test_nonzero_minor_is_a_certificate_not_a_matching_rank_claim(self):
        rows = [[1, 2, 0], [2, 4, 1]]
        self.assertEqual(D.independence_minor(rows, 101),
                         {"columns": [0, 2], "determinant": 1})
        with self.assertRaises(AssertionError):
            D.independence_minor([rows[0], rows[0]], 101)
        # A modular upper bound on rank, unlike a nonzero minor, does NOT lift.
        self.assertEqual(Matrix([[1, 0], [0, 101]]).rank(), 2)
        self.assertEqual(nmod_mat([[1, 0], [0, 101]], 101).rank(), 1)

    def test_commutant_covers_all_matrix_positions(self):
        p = 101
        a = nmod_mat([[1, 0], [0, 2]], p)
        b = nmod_mat([[0, 1], [1, 0]], p)
        self.assertEqual(len(D.commutant([a], 2, p)), 2)
        both = D.commutant([a, b], 2, p)
        self.assertEqual(len(both), 1)
        self.assertEqual(both[0], nmod_mat([[1, 0], [0, 1]], p))
        jordan = nmod_mat([[1, 1], [0, 1]], p)
        self.assertEqual(len(D.commutant([jordan], 2, p)), 2)
        self.assertNotEqual(a*b, b*a)

    def test_tensor_summand_copy_order(self):
        p, n = 101, D.N
        entries = [[(2*i+3*j+int(i == j)) % p for j in range(n)] for i in range(n)]
        scalars = list(range(n))
        got = D.rho_endomorphism(scalars, nmod_mat(entries, p), p)
        expected = Matrix.diag(Matrix.diag(*scalars), kronecker_product(Matrix(entries), Matrix.eye(n)))
        self.assertEqual(got, nmod_mat([list(map(int, row)) for row in expected.tolist()], p))
        self.assertNotEqual(got[n, n+n], got[n, n+1])
        outer = D.rho_endomorphism(scalars, nmod_mat(entries, p), p, outer_copy=True)
        outer_expected = Matrix.diag(Matrix.diag(*scalars), kronecker_product(Matrix.eye(n), Matrix(entries)))
        self.assertEqual(outer, nmod_mat([list(map(int, row)) for row in outer_expected.tolist()], p))
        self.assertNotEqual(outer, got)

    def test_partial_trace_of_identity_has_the_spherical_dimension(self):
        p, d, n = 1004089, 883648, D.N
        self.assertEqual((d*d-n*d-n) % p, 0)
        unit = nmod_mat([[int(i == j) for j in range(n)] for i in range(n)], p)
        large = D.rho_endomorphism([1]*n, unit, p)
        scalars, matrix = D.right_partial_trace([unit]*n, large, d, p)
        self.assertEqual(scalars, [d]*n)
        self.assertEqual(matrix, d*unit)

    def test_partial_trace_is_characterized_by_the_weighted_trace_pairing(self):
        p, d, n = 1004089, 883648, D.N
        size = n+n*n
        groups = [nmod_mat([[(g+2*i+3*j+i*j) % p for j in range(n)]
                            for i in range(n)], p) for g in range(n)]
        H = nmod_mat([[(i+2*j+i*j) % p for j in range(size)] for i in range(size)], p)
        s, m = D.right_partial_trace(groups, H, d, p)
        tr = lambda A: sum(int(A[i, i]) for i in range(A.nrows())) % p
        # All 306 dual matrix units, independently evaluated by their trace
        # pairing; off-diagonal indices are deliberately transposed by trace.
        for g in range(n):
            self.assertEqual(s[g], d*int(H[g, g]) % p)
        for a in range(n):
            for aa in range(n):
                expected = (sum(int(G[aa, a]) for G in groups)
                            + d*sum(int(H[n+aa*n+b, n+a*n+b]) for b in range(n))) % p
                self.assertEqual(d*int(m[aa, a]) % p, expected)
        t = [g+1 for g in range(n)]
        T = nmod_mat([[i+2*j+int(i == j) for j in range(n)] for i in range(n)], p)
        paired = (sum(t[g]*s[g] for g in range(n))+d*tr(T*m)) % p
        direct = (sum(tr(T*G) for G in groups)+d*tr(D.rho_endomorphism(t, T, p)*H)) % p
        self.assertEqual(paired, direct)
        # Omitting quantum-dimension weights is not an alternative encoding.
        wrong = (sum(t[g]*int(H[g, g]) for g in range(n))+tr(T*m)) % p
        self.assertNotEqual(wrong, direct)

    def test_partial_trace_bimodule_property(self):
        p, d, n = 1004089, 883648, D.N
        size = n+n*n
        groups = [nmod_mat([[g+i-j for j in range(n)] for i in range(n)], p) for g in range(n)]
        H = nmod_mat([[i+3*j+i*j for j in range(size)] for i in range(size)], p)
        left = ([g+2 for g in range(n)], nmod_mat([[i+2*j for j in range(n)] for i in range(n)], p))
        right = ([g+5 for g in range(n)], nmod_mat([[3*i+j for j in range(n)] for i in range(n)], p))
        s, m = D.right_partial_trace(groups, H, d, p)
        modified = D.right_partial_trace([left[1]*G*right[1] for G in groups],
            D.rho_endomorphism(*left, p)*H*D.rho_endomorphism(*right, p), d, p)
        self.assertEqual(modified, ([a*b*c % p for a, b, c in zip(left[0], s, right[0])], left[1]*m*right[1]))

    def test_partial_trace_is_invariant_under_the_extra_radical_sign(self):
        p, d, n = 1004089, 883648, D.N
        size = n+n*n
        groups = [nmod_mat([[g+i+2*j for j in range(n)] for i in range(n)], p) for g in range(n)]
        H = nmod_mat([[1+2*i+3*j+i*j for j in range(size)] for i in range(size)], p)
        unit = nmod_mat([[int(i == j) for j in range(n)] for i in range(n)], p)
        sign = D.rho_endomorphism([1]*n, -unit, p)
        self.assertNotEqual(sign*H*sign, H)
        self.assertEqual(D.right_partial_trace(groups, sign*H*sign, d, p),
                         D.right_partial_trace(groups, H, d, p))

    def test_generated_algebra_includes_mixed_noncommuting_words(self):
        p, n = 101, D.N
        a, b = nmod_mat(n, n, p), nmod_mat(n, n, p)
        a[0, 1], b[1, 0] = 1, 1
        basis, words = D.generated_algebra([("A", ([0]*n, a)), ("B", ([0]*n, b))], p)
        self.assertEqual(len(basis), 5)  # identity plus the full M_2 block
        self.assertIn("AB", words)
        self.assertIn("BA", words)

    def test_group_test_objects_use_complete_domains(self):
        # 17 divides p-1, and this independently selected z has exact order17.
        p = 103
        z = next(v for v in range(2, p) if pow(v, 17, p) == 1)
        self.assertEqual(D.group_crossings(p, z), 17*(17*17+17))

    def test_separating_generator_certificate_covers_scalar_and_matrix_blocks(self):
        p = 101
        # One pure scalar summand, one shared with two scalar blocks, and one
        # matrix-only summand. The matrix is not presented diagonally.
        matrix = nmod_mat([[3, 1], [0, 2]], p)
        proof = D.spectral_certificate([1, 2, 2], matrix, p)
        self.assertEqual(proof["power_dimension"], 3)
        self.assertEqual(proof["group_value_classes"], [[0], [1, 2]])
        self.assertEqual(proof["rho_polynomial_at_group_values"], [2, 0, 0])
        self.assertNotEqual(proof["rho_discriminant"], 0)
        polynomial = nmod_poly(proof["annihilating_polynomial"], p)
        self.assertEqual(polynomial, nmod_poly([-6, 11, -6, 1], p))
        self.assertNotEqual(proof["power_minor"]["determinant"], 0)
        self.assertCountEqual(proof["finite_field_projector_blocks"], [
            {"factor_degree": 1, "scalar_indices": [0], "rho_rank": 0},
            {"factor_degree": 1, "scalar_indices": [1, 2], "rho_rank": 1},
            {"factor_degree": 1, "scalar_indices": [], "rho_rank": 1}])

    def test_power_independence_is_not_squarefree_or_commutative_ambient_algebra(self):
        jordan = nmod_mat([[2, 1], [0, 2]], 101)
        proof = D.spectral_certificate([1], jordan, 101)
        self.assertEqual(proof["power_dimension"], 3)
        self.assertEqual(proof["rho_discriminant"], 0)
        self.assertEqual(proof["annihilator_discriminant"], 0)
        self.assertIsNone(proof["finite_field_projector_blocks"])
        # Its generated algebra is commutative but the ambient scalar+M_2
        # algebra has dimension5. A matching exact dimension is indispensable.
        self.assertLess(proof["power_dimension"], 1+jordan.nrows()**2)

    def test_repeated_rho_character_cannot_support_multiplicity_free_inference(self):
        matrix = nmod_mat([[2, 0], [0, 2]], 101)
        proof = D.spectral_certificate([1], matrix, 101)
        self.assertEqual(proof["power_dimension"], 2)
        self.assertEqual(proof["rho_discriminant"], 0)
        self.assertNotEqual(proof["annihilator_discriminant"], 0)
        self.assertIn({"factor_degree": 1, "scalar_indices": [], "rho_rank": 2},
                      proof["finite_field_projector_blocks"])

    def test_finite_irreducible_factor_is_not_a_complex_simple(self):
        proof = D.spectral_certificate([1], nmod_mat([[0, -1], [1, 0]], 3), 3)
        self.assertEqual(proof["power_dimension"], 3)
        self.assertNotEqual(proof["rho_discriminant"], 0)
        self.assertCountEqual(proof["finite_field_projector_blocks"], [
            {"factor_degree": 1, "scalar_indices": [0], "rho_rank": 0},
            {"factor_degree": 2, "scalar_indices": [], "rho_rank": 2}])

    def test_modular_roots_require_an_exact_root_argument_before_collision_lifting(self):
        p = 101
        # q(2)=0 mod101 does not imply q(2)=0 over Q, even at good reduction.
        q = lambda x: (x-1)*(x-103)
        self.assertEqual(q(2) % p, 0)
        self.assertNotEqual(q(2), 0)
        self.assertNotEqual(nmod_poly([103, -104, 1], p).discriminant(), 0)
        # Two distinct exact roots CAN collide when reduction is not squarefree.
        self.assertEqual(nmod_poly([102, -103, 1], p).discriminant(), 0)


if __name__ == "__main__":
    unittest.main()
