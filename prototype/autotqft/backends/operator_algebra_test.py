"""Independent dense controls for finite relations, grading and linear scope."""

from copy import deepcopy
from itertools import product
import random
import unittest

import sympy as sp

from autotqft.backends.operator_algebra import Algebra, BudgetExceeded, evaluate, local_basis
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


def dense(algebra, terms):
    dimensions = [site[0] for site in algebra.sites]
    result = sp.zeros(int(sp.prod(dimensions)))
    for word, coefficient in terms.items():
        result += coefficient*sp.kronecker_product(*(local_basis(d)[i] for d, i in zip(dimensions, word)))
    return result


class OperatorAlgebraTest(unittest.TestCase):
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
