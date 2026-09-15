"""Independent dense controls for finite relations, grading and linear scope."""

from copy import deepcopy
from itertools import product
import random
import unittest

import sympy as sp

from autotqft.backends.operator_algebra import Algebra, BudgetExceeded, Unresolved, evaluate, local_basis
from autotqft.lattice.expressions import constant


X = [[0, 1], [1, 0]]
Y = [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]
Z = [[1, 0], [0, -1]]


def local(index, name):
    return {"local": [index, name]}


def pair(a, b):
    return {"product": [local(0, a), local(1, b)]}


def problem(n=2):
    return {"spaces": {"q": {"operators": {"X": X, "Y": Y, "Z": Z}}},
            "sites": ["q"]*n, "operators": {}, "relations": []}


def clock_problem(order):
    phase = lambda k: {"phase_pi": {"rational": [2*k, order]}}
    clock = [[phase(a) if a == b else 0 for b in range(order)] for a in range(order)]
    shift = [[int(a == (b+1) % order) for b in range(order)] for a in range(order)]
    return {"spaces": {"q": {"operators": {"clock": clock, "shift": shift}}},
            "sites": ["q"], "operators": {"Z": local(0, "clock"), "X": local(0, "shift")},
            "relations": [{"left": {"product": ["Z", "X"]},
                           "right": {"scale": [phase(1), {"product": ["X", "Z"]}]}},
                          {"left": {"commutator": ["Z", "X"]}, "right": 0}]}


def dense(algebra, terms):
    dimensions = [site[0] for site in algebra.sites]
    result = sp.zeros(int(sp.prod(dimensions)))
    for word, coefficient in terms.items():
        result += coefficient*sp.kronecker_product(*(local_basis(d)[i] for d, i in zip(dimensions, word)))
    return result


class OperatorAlgebraTest(unittest.TestCase):
    def test_clock_relations_and_elimination_without_a_fixed_number_field(self):
        # Direct actions are X|j>=|j+1 mod n> and Z|j>=omega**j|j>.
        # They imply ZX=omega XZ, including the closing action, but not ZX=XZ.
        for order in (3, 5):
            with self.subTest(order=order):
                p = clock_problem(order)
                result = evaluate(p, constant)
                self.assertEqual([r["holds"] for r in result["relations"]], [True, False])
                self.assertTrue(result["relations"][1]["residual"])
                p["unknown"] = {"name": "Q", "basis": [1, "X", "Z"]}
                p["relations"] = [{"left": {"commutator": ["Q", "Z"]}, "right": 0}]
                solved = evaluate(p, constant, "solve")
                self.assertEqual(solved["operator_freedom_dimension"], 2)
                self.assertEqual(solved["coefficient_nullity"], 2)
                self.assertTrue(all(v[1] == "0" for v in solved["coefficient_directions"]))
                # The trace of any commutator is zero; an identity RHS cannot
                # be reached, even if a pivot uses non-radical scalar spelling.
                p["relations"][0]["right"] = 1
                self.assertEqual(evaluate(p, constant, "solve")["status"], "no_solution_in_declared_span")

    def test_algebraic_coefficients_do_not_require_cyclotomic_coordinates(self):
        x = sp.Symbol("x")
        alpha = sp.CRootOf(x**3-x-1, 0)
        scalar = lambda value: alpha if value == "alpha" else constant(value)
        p = problem(1)
        p["operators"] = {"A": {"scale": ["alpha", local(0, "X")]}}
        p["relations"] = [{"left": {"sum": [{"product": ["A", "A", "A"]},
                                             {"scale": [-1, "A"]}]},
                           "right": local(0, "X")},
                          {"left": "A", "right": local(0, "X")}]
        result = evaluate(p, scalar)
        self.assertEqual([r["holds"] for r in result["relations"]], [True, False])

    def test_parameterized_local_matrix_and_coefficient_expand_equally_without_rank_claim(self):
        parameter = sp.Symbol("a", real=True)
        scalar = lambda x: parameter if x == "a" else constant(x)
        first = {"spaces": {"s": {"operators": {"A": [[0, "a"], ["a", 0]]}}},
                 "sites": ["s"], "operators": {"H": {"local": [0, "A"]}}}
        second = deepcopy(first)
        second["spaces"]["s"]["operators"]["A"] = X
        second["operators"]["H"] = {"scale": ["a", {"local": [0, "A"]}]}
        self.assertEqual(evaluate(first, scalar, "expand")["operators"],
                         evaluate(second, scalar, "expand")["operators"])
        second["unknown"] = {"name": "Q", "basis": [1]}
        second["relations"] = [{"left": {"product": ["H", "Q"]}, "right": 0}]
        with self.assertRaisesRegex(Unresolved, "rank-stratum"):
            evaluate(second, scalar, "solve")
        # a=0 permits every Q, whereas a=1 forces Q=0. A generic pivot must
        # not silently close both branches of this parameterized question.
        zero = evaluate(second, lambda x: sp.Integer(0) if x == "a" else constant(x), "solve")
        one = evaluate(second, lambda x: sp.Integer(1) if x == "a" else constant(x), "solve")
        self.assertEqual(zero["operator_freedom_dimension"], 1)
        self.assertEqual(one["operator_freedom_dimension"], 0)

    def test_parameter_dependent_operator_quotient_is_not_generic_rank_coverage(self):
        p = problem(1)
        p["unknown"] = {"name": "Q", "basis": [{"scale": ["a", local(0, "X")]}]}
        # Every coefficient solves this equation; the image is {0} at a=0
        # and span_R(X) elsewhere. Constraint rank alone cannot detect this.
        p["relations"] = [{"left": {"commutator": ["Q", local(0, "X")]}, "right": 0}]
        scalar = lambda x: sp.Symbol("a", real=True) if x == "a" else constant(x)
        with self.assertRaisesRegex(Unresolved, "rank-stratum"):
            evaluate(p, scalar, "solve")
        for value, dimension in ((0, 0), (1, 1)):
            result = evaluate(p, lambda x: sp.Integer(value) if x == "a" else constant(x), "solve")
            self.assertEqual(result["coefficient_nullity"], 1)
            self.assertEqual(result["operator_freedom_dimension"], dimension)

    def test_physical_parameter_cannot_alias_an_internal_unknown_coordinate(self):
        p = problem(1)
        p["unknown"] = {"name": "Q", "basis": [local(0, "X")]}
        p["relations"] = [{"left": "Q", "right": {"scale": ["a", local(0, "X")]}}]
        for name in ("a", "c0"):
            scalar = lambda x: sp.Symbol(name, real=True) if x == "a" else constant(x)
            with self.subTest(parameter=name), self.assertRaisesRegex(Unresolved, "rank-stratum"):
                evaluate(p, scalar, "solve")
        result = evaluate(p, lambda x: sp.Integer(2) if x == "a" else constant(x), "solve")
        self.assertEqual(result["coefficient_nullity"], 0)
        self.assertEqual(result["particular_coefficients"], ["2"])

    def test_expansion_of_interacting_fermions_against_occupation_action(self):
        # Direct Fock action is independent of tensor-basis multiplication.
        states = list(product((0, 1), repeat=4))
        def fock_word(word):
            matrix = sp.zeros(16)
            for column, state in enumerate(states):
                ket, amplitude = list(state), 1
                for site, creation in reversed(word):
                    if ket[site] == creation:
                        break
                    amplitude *= (-1)**sum(ket[:site])
                    ket[site] = int(creation)
                else:
                    matrix[states.index(tuple(ket)), column] = amplitude
            return matrix

        def expression(word):
            return {"product": [{"adjoint": local(i, "c")} if creation else local(i, "c")
                                for i, creation in word]}
        words = {
            "adjacent": [(0, 1), (1, 0)],
            "closing_bond": [(0, 1), (3, 0)],
            "density_interaction": [(0, 1), (0, 0), (3, 1), (3, 0)],
            "pair_transfer": [(0, 1), (2, 1), (3, 0), (1, 0)],
            "three_densities": [(0, 1), (0, 0), (1, 1), (1, 0), (2, 1), (2, 0)],
        }
        p = {"spaces": {"f": {"parity": [1, -1], "operators": {"c": [[0, 1], [0, 0]]}}},
             "sites": ["f"]*4, "operators": {name: expression(word) for name, word in words.items()}}
        # A coefficient outside the old fixed Q(zeta8) domain, without a new codec.
        p["operators"]["density_interaction"] = {"scale": [{"sqrt": 3}, p["operators"]["density_interaction"]]}
        p["operators"]["H"] = {"sum": ["adjacent", {"adjoint": "adjacent"},
            "closing_bond", {"adjoint": "closing_bond"}, "density_interaction",
            "pair_transfer", {"adjoint": "pair_transfer"}, "three_densities"]}
        result = evaluate(p, constant, "expand")
        self.assertEqual(result["representation"], "ordinary_tensor_product")
        bases = [sp.Matrix([[sp.sympify(x) for x in row] for row in rows])
                 for rows in result["local_basis_matrices"]["2"]]
        expected = {name: fock_word(word) for name, word in words.items()}
        expected["density_interaction"] *= sp.sqrt(3)
        expected["H"] = (expected["adjacent"] + expected["adjacent"].H +
            expected["closing_bond"] + expected["closing_bond"].H + expected["density_interaction"] +
            expected["pair_transfer"] + expected["pair_transfer"].H + expected["three_densities"])
        for name, record in result["operators"].items():
            actual = sum((sp.sympify(t["coefficient"])*sp.kronecker_product(
                *(bases[i] for i in t["basis_ids"])) for t in record["terms"]), sp.zeros(16))
            self.assertEqual(actual, expected[name], name)
        self.assertEqual(result["operators"]["density_interaction"]["support"], [0, 3])
        self.assertEqual(result["operators"]["adjacent"]["support"], [0, 1])
        self.assertEqual(result["operators"]["closing_bond"]["support"], [0, 1, 2, 3])
        # Losing the middle string changes the matrix, even on a short ring.
        bare = sp.kronecker_product(sp.Matrix([[0, 0], [1, 0]]), sp.eye(2), sp.eye(2),
                                    sp.Matrix([[0, 1], [0, 0]]))
        self.assertNotEqual(bare, expected["closing_bond"])

    def test_expansion_has_no_local_dimension_or_factor_whitelist(self):
        matrix = sp.zeros(9); matrix[0, 8] = sp.sqrt(3)
        p = {"spaces": {"q": {"operators": {"A": [[{"sqrt": 3} if x else 0 for x in row]
                                                   for row in matrix.tolist()]}}},
             "sites": ["q"], "operators": {"A": local(0, "A")}}
        result = evaluate(p, constant, "expand")
        actual = sum((sp.sympify(t["coefficient"])*sp.Matrix(result["local_basis_matrices"]["9"][t["basis_ids"][0]])
                      for t in result["operators"]["A"]["terms"]), sp.zeros(9))
        self.assertEqual(actual, matrix)
        p = problem(33); del p["relations"]
        p["operators"] = {"far": local(32, "Z")}
        self.assertEqual(evaluate(p, constant, "expand")["operators"]["far"]["support"], [32])
        p = problem(1)
        p["unknown"] = {"name": "Q", "basis": [0]*65}
        p["relations"] = [{"left": "Q", "right": 0}]
        answer = evaluate(p, constant, "solve")
        self.assertEqual((answer["coefficient_nullity"], answer["operator_freedom_dimension"]), (65, 0))

    def test_expansion_does_not_discard_constraints(self):
        p = problem(1); p["operators"] = {"A": local(0, "X")}
        p["relations"] = [{"left": 1, "right": 0}]
        with self.assertRaisesRegex(ValueError, "Expansion"):
            evaluate(p, constant, "expand")
        del p["relations"]
        p["unknown"] = {"name": "Q", "basis": [1]}
        with self.assertRaisesRegex(ValueError, "Expansion"):
            evaluate(p, constant, "expand")

    def test_arbitrary_local_matrices_against_direct_kronecker(self):
        rng = random.Random(734)
        for dimensions in ((2, 2), (2, 3), (3, 2)):
            for _ in range(3):
                a = sp.Matrix(dimensions[0], dimensions[0], lambda i,j: rng.randrange(-2,3))
                b = sp.Matrix(dimensions[1], dimensions[1], lambda i,j: rng.randrange(-2,3))
                p = {"spaces": {"a": {"operators": {"A": [[int(x) for x in row] for row in a.tolist()]}},
                                "b": {"operators": {"B": [[int(x) for x in row] for row in b.tolist()]}}}, "sites": ["a","b"]}
                alg = Algebra(p, constant)
                expression = {"product": [local(0,"A"), {"adjoint": local(0,"A")}, local(1,"B")]}
                self.assertEqual(dense(alg, alg.expression(expression)), sp.kronecker_product(a*a.H,b))

    def test_fermion_signs_and_mixed_parity(self):
        annihilation = [[0,1],[0,0]]
        p = {"spaces": {"f": {"operators": {"c": annihilation, "mixed": [[1,1],[0,1]]},
                                      "parity": [1,-1]}}, "sites": ["f"]*3,
             "relations": [{"left": {"anticommutator": [local(0,"c"),local(2,"c")]}, "right": 0},
                           {"left": {"anticommutator": [local(2,"c"),{"adjoint":local(2,"c")}]}, "right": 1}]}
        self.assertEqual(evaluate(p,constant)["status"], "relations_hold")
        alg = Algebra(p,constant)
        expected = sp.eye(8)+sp.kronecker_product(sp.Matrix(Z),sp.Matrix(Z),sp.Matrix(annihilation))
        self.assertEqual(dense(alg,alg.expression(local(2,"mixed"))),expected)
        self.assertNotEqual(dense(alg,alg.expression({"commutator":[local(0,"c"),local(2,"c")]})),sp.zeros(8))

    def test_total_charge_allows_cancellation_between_named_terms(self):
        p=problem(); p['operators']['H']={'sum':[pair('X','X'),pair('Y','Y')]}
        p['operators']['Q']={'sum':[local(0,'Z'),local(1,'Z')]}
        p['relations']=[{'left':{'commutator':['H','Q']},'right':0}]
        self.assertEqual(evaluate(p,constant)['status'],'relations_hold')
        p['operators']['H']=pair('X','X')
        result=evaluate(p,constant)
        self.assertEqual(result['status'],'relations_do_not_hold')
        self.assertEqual(result['phase_assessment'],'not_assessed')

    def test_hamiltonian_synthesis_and_inverse_charge_search(self):
        p=problem(); p['operators']['Q']={'sum':[local(0,'Z'),local(1,'Z')]}
        p['unknown']={'name':'H','basis':[pair('X','X'),pair('Y','Y'),pair('Z','Z'),pair('X','Y'),pair('Y','X')]}
        p['relations']=[{'left':{'commutator':['H','Q']},'right':0}]
        answer=evaluate(p,constant,'solve')
        self.assertEqual(answer['operator_freedom_dimension'],3)
        for vector in answer['coefficient_directions']:
            a,b,c,d,e=map(sp.Rational,vector)
            self.assertEqual(a,b); self.assertEqual(d,-e)
        p['operators']={'H':{'sum':[pair('X','X'),pair('Y','Y')]}}
        p['unknown']={'name':'Q','basis':[local(0,'Z'),local(1,'Z')]}
        answer=evaluate(p,constant,'solve')
        self.assertEqual(answer['operator_freedom_dimension'],1)
        self.assertEqual(answer['coefficient_directions'][0][0],answer['coefficient_directions'][0][1])

    def test_redundant_basis_and_real_complex_directions(self):
        p=problem(1); p['unknown']={'name':'Q','basis':[local(0,'X'),local(0,'X'),0]}
        p['relations']=[{'left':{'commutator':['Q',local(0,'Z')]},'right':0}]
        result=evaluate(p,constant,'solve')
        self.assertEqual(result['coefficient_nullity'],2)
        self.assertEqual(result['operator_freedom_dimension'],0)
        p['unknown']['basis']=[local(0,'X'),{'scale':[{'complex':[0,1]},local(0,'X')]}]
        p['relations']=[{'left':{'commutator':['Q',local(0,'X')]},'right':0}]
        self.assertEqual(evaluate(p,constant,'solve')['operator_freedom_dimension'],2)

    def test_affine_empty_and_nonlinear_scopes(self):
        p=problem(1); p['unknown']={'name':'Q','basis':[local(0,'X')]}
        p['relations']=[{'left':'Q','right':{'scale':[2,local(0,'X')]}}]
        self.assertEqual(evaluate(p,constant,'solve')['particular_coefficients'],['2'])
        p['relations'][0]['right']=local(0,'Z')
        self.assertEqual(evaluate(p,constant,'solve')['status'],'no_solution_in_declared_span')
        p['relations']=[{'left':{'product':['Q','Q']},'right':1}]
        with self.assertRaisesRegex(ValueError,'Nonlinear'): evaluate(p,constant,'solve')

    def test_unsupported_inputs_and_budget_are_not_relation_failures(self):
        p=problem(); p['sites']=['missing']
        with self.assertRaises(ValueError): evaluate(p,constant)
        p=problem(); alg=Algebra(p,constant,max_products=0)
        with self.assertRaises(BudgetExceeded): alg.expression(pair('X','Y'))
        p['spaces']['q']['parity']=[1,0]
        with self.assertRaises(ValueError): evaluate(p,constant)

    def test_malformed_operands_are_not_silently_discarded(self):
        p = problem()
        p['operators']['A'] = local(0, 'X')
        for expression in ({'scale': [1, 0, local(0, 'X')]},
                           {'sum': {'A': local(0, 'Z')}},
                           {'product': 'A'},
                           {'commutator': 'AA'},
                           {'anticommutator': 'AA'}):
            p['relations'] = [{'left': expression, 'right': 0}]
            with self.assertRaises(ValueError):
                evaluate(p, constant)
        alg = Algebra(p, constant)
        alg.expression(local(1, 'X'))
        with self.assertRaises(ValueError):
            alg.expression(local(True, 'X'))


if __name__ == '__main__': unittest.main()
