"""Whole-associator controls of experimental generator propagation."""
from itertools import permutations, product
import unittest

import sympy as S
from sympy.polys.matrices.exceptions import DMNonInvertibleMatrixError

from autotqft.verification.category_test import field_a4
from matrix_controls import Trees, mixed_gauge
from propagation import generation, reconstruct


class PropagationTest(unittest.TestCase):
    def data(self, mixed=False):
        _, spec = field_a4()
        calc = Trees(mixed_gauge(spec) if mixed else spec)
        return calc, {k:v for k,v in calc.F.items() if k[0] == "3"}

    def test_complete_multiplicity_two_and_nondiagonal_basis(self):
        for mixed in (False, True):
            calc, seed = self.data(mixed)
            found, steps = reconstruct(calc.labels, calc.unit, calc.N, ["3"], seed, calc.K)
            self.assertEqual(found, calc.F)
            self.assertEqual(len(seed), 93)
            self.assertEqual(len(found), 123)
            self.assertEqual(steps, [("1p","3","3"),("1pp","3","3")])

    def test_noncommutative_fusion_and_two_generators(self):
        labels = tuple("".join(map(str,p)) for p in permutations(range(3)))
        unit = "012"
        mul = lambda a,b: "".join(a[int(i)] for i in b)
        N = {(a,b,mul(a,b)):1 for a,b in product(labels,repeat=2)}
        self.assertTrue(any(mul(a,b) != mul(b,a) for a,b in product(labels,repeat=2)))
        def gauge(a,b):
            return S.QQ(2)**(0 if unit in (a,b) else (labels.index(a)*labels.index(b))%3)
        F = {(a,b,c,mul(mul(a,b),c),mul(a,b),mul(b,c),1,1,1,1):
             gauge(a,b)*gauge(mul(a,b),c)/gauge(b,c)/gauge(a,mul(b,c))
             for a,b,c in product(labels,repeat=3) if unit not in (a,b,c)}
        generators = ("102","120")
        seed = {k:v for k,v in F.items() if k[0] in generators}
        found, _ = reconstruct(labels,unit,N,generators,seed,S.QQ)
        self.assertEqual(found,F)
        with self.assertRaisesRegex(ValueError,"do not generate"):
            generation(labels,unit,N,["102"])

    def test_missing_zero_extra_and_singular_seed_are_not_completion(self):
        calc, seed = self.data()
        zero = next(k for k,v in seed.items() if not v)
        missing = dict(seed)
        del missing[zero]
        with self.assertRaisesRegex(ValueError,"missing or extra"):
            reconstruct(calc.labels,calc.unit,calc.N,["3"],missing,calc.K)
        extra = dict(seed)
        extra[next(k for k in calc.F if k[0] == "1p")] = calc.K.zero
        with self.assertRaisesRegex(ValueError,"only nonunit generator"):
            reconstruct(calc.labels,calc.unit,calc.N,["3"],extra,calc.K)
        singular = {k:calc.K.zero for k in seed}
        with self.assertRaises(DMNonInvertibleMatrixError):
            reconstruct(calc.labels,calc.unit,calc.N,["3"],singular,calc.K)

    def test_selected_targets_equal_full_table_and_preserve_missing_data(self):
        calc, seed = self.data(mixed=True)
        targets = [k for k in calc.F if k[0] == "1pp"]
        found, _ = reconstruct(calc.labels,calc.unit,calc.N,["3"],seed,calc.K,
                               targets=targets)
        self.assertEqual(found,{k:calc.F[k] for k in targets})
        self.assertLess(len(found),len(calc.F))
        reversed_found, _ = reconstruct(calc.labels,calc.unit,calc.N,["3"],seed,calc.K,
                                        targets=reversed(targets))
        self.assertEqual(found,reversed_found)
        with self.assertRaisesRegex(ValueError,"admissible"):
            reconstruct(calc.labels,calc.unit,calc.N,["3"],seed,calc.K,
                        targets=[targets[0][:-1]+(99,)])

    def test_selected_query_does_not_decode_the_entire_seed(self):
        calc, seed = self.data()
        reads = []
        class Observed(dict):
            def __getitem__(self,key):
                reads.append(key)
                return super().__getitem__(key)
        target = next(k for k in calc.F if k[:3] == ("1p",)*3)
        found, _ = reconstruct(calc.labels,calc.unit,calc.N,["3"],Observed(seed),calc.K,
                               targets=[target])
        self.assertEqual(found,{target:calc.F[target]})
        self.assertGreater(len(reads),0)
        self.assertLess(len(set(reads)),len(seed))
        partial = {k:seed[k] for k in reads}
        partial_found, _ = reconstruct(calc.labels,calc.unit,calc.N,["3"],partial,calc.K,
                                       targets=[target])
        self.assertEqual(partial_found,found)
        del partial[reads[0]]
        with self.assertRaises(KeyError):
            reconstruct(calc.labels,calc.unit,calc.N,["3"],partial,calc.K,targets=[target])

    def test_invertible_seeds_need_not_extend_coherently(self):
        calc, seed = self.data()
        changed = {k:2*v if k[:4] == ("3",)*4 else v for k,v in seed.items()}
        found, _ = reconstruct(calc.labels,calc.unit,calc.N,["3"],changed,calc.K)
        calc.F = found
        self.assertTrue(calc.invertible_blocks()["invertible"])
        # Independent fusion-tree paths, not the producer's entry formula.
        checked = calc.pentagons(calc.labels)
        self.assertEqual(sum(checked["counts"].values()),1846)
        self.assertEqual(len(checked["failed_blocks"]),36)

    def test_bad_domain_and_non_generating_seed(self):
        calc, seed = self.data()
        with self.assertRaisesRegex(ValueError,"do not generate"):
            reconstruct(calc.labels,calc.unit,calc.N,["1p"],{},calc.K)
        for bad in (0,False,-1):
            with self.assertRaisesRegex(ValueError,"positive spectator"):
                reconstruct(calc.labels,calc.unit,calc.N,["3"],seed,calc.K,copy=bad)
        wrong = dict(calc.N)
        wrong[calc.unit,"3","3"] = 2
        with self.assertRaisesRegex(ValueError,"strict unit"):
            reconstruct(calc.labels,calc.unit,wrong,["3"],seed,calc.K)


if __name__ == "__main__":
    unittest.main()
