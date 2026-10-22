"""Controls of necessary seed equations and independent selected-tree replay."""
from itertools import product
import unittest

import sympy as S

from autotqft.completion.pentagon import pentagon_coordinates, pentagon_terms
from autotqft.verification.category_test import field_a4
from matrix_controls import Trees, mixed_gauge
from seed_compatibility import block_checks, evaluate, tree_residual, unit_value


class SeedControls(unittest.TestCase):
    def test_selected_blocks_preserve_completeness_and_singular_values(self):
        N = [[[1]]]
        key = (0,)*6+(1,1,1,1)
        self.assertTrue(block_checks(S.QQ,N,{key:S.QQ.one})[0]["invertible"])
        self.assertFalse(block_checks(S.QQ,N,{key:S.QQ.zero})[0]["invertible"])
        with self.assertRaisesRegex(ValueError,"missing or extra"):
            block_checks(S.QQ,N,{key[:-1]+(2,):S.QQ.one})
        with self.assertRaisesRegex(ValueError,"missing or extra"):
            block_checks(S.QQ,N,{key:S.QQ.one,key[:-1]+(2,):S.QQ.one})

    def test_known_genuine_multiplicity_in_two_bases(self):
        _, spec = field_a4()
        for doc in (spec,mixed_gauge(spec)):
            calc = Trees(doc)
            read = lambda key:calc.f(*key)
            coordinates = [c for c in pentagon_coordinates(calc.labels,calc.N,inputs=("3",)*4)
                           if c[5] in (calc.unit,"3")]
            self.assertTrue(coordinates)
            for coordinate in coordinates:
                self.assertFalse(evaluate(calc.K,pentagon_terms(calc.labels,calc.N,coordinate),read))
            # Distinct spectator and internal multiplicity coordinates.
            for coordinate in (coordinates[0],coordinates[-1],
                               next(c for c in coordinates if c[9] == 2)):
                self.assertFalse(tree_residual(calc.K,calc.labels,calc.unit,calc.N,read,coordinate))

    def test_invertible_seed_conflict_is_seen_by_independent_trees(self):
        _, spec = field_a4()
        calc = Trees(mixed_gauge(spec))
        def read(key):
            return calc.f(*key)*(2 if key[:4] == ("3",)*4 else 1)
        failing = []
        for coordinate in pentagon_coordinates(calc.labels,calc.N,inputs=("3",)*4):
            if coordinate[5] not in (calc.unit,"3"):
                continue
            value = evaluate(calc.K,pentagon_terms(calc.labels,calc.N,coordinate),read)
            if value:
                failing.append((coordinate,value))
        self.assertTrue(failing)
        for coordinate,value in (failing[0],failing[-1]):
            self.assertEqual(tree_residual(calc.K,calc.labels,calc.unit,calc.N,read,coordinate),value)

    def test_missing_factor_is_not_masked_by_known_zero(self):
        with self.assertRaises(KeyError):
            evaluate(S.QQ,[(1,((0,),(1,)))],{(0,):S.QQ.zero}.__getitem__)

    def test_units_and_nontrivial_pointed_associator(self):
        labels, N = (0,1), {(a,b,(a+b)%2):1 for a,b in product(range(2),repeat=2)}
        def read(key):
            return unit_value(S.QQ,0,key) if 0 in key[:3] else -S.QQ.one
        for coordinate in pentagon_coordinates(labels,N):
            actual = evaluate(S.QQ,pentagon_terms(labels,N,coordinate),read)
            self.assertFalse(actual)
            self.assertEqual(tree_residual(S.QQ,labels,0,N,read,coordinate),actual)
        with self.assertRaises(KeyError):
            unit_value(S.QQ,0,(1,1,1,1,0,0,1,1,1,1))


if __name__ == "__main__":
    unittest.main()
