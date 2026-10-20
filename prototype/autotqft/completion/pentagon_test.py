"""Selected-domain and adverse controls; full-polynomial/tree tests are separate."""

from itertools import permutations, product
import unittest

from autotqft.completion import pentagon as P


class PentagonTest(unittest.TestCase):
    def test_selected_domains_equal_complete_ordered_stream(self):
        labels = list(permutations(range(3)))
        fusion = {(a, b, tuple(a[b[i]] for i in range(3))): 1
                  for a, b in product(labels, repeat=2)}
        complete = list(P.pentagon_coordinates(labels, fusion))
        for inputs in (tuple(labels[:4]), (labels[-1],)*4):
            for outputs in (labels, list(reversed(labels)), []):
                expected = [c for out in outputs for c in complete
                            if c[:4] == inputs and c[4] == out]
                self.assertEqual(list(P.pentagon_coordinates(
                    labels, fusion, inputs=inputs, outputs=outputs)), expected)
        self.assertEqual(len(complete), len(labels)**4)
        self.assertEqual(sum(1 for _ in P.pentagon_coordinates(
            labels, fusion, inputs=tuple(labels[:4]))), 1)

    def test_multiplicity_three_and_dense_zeros(self):
        labels = [0, 1, "x"]
        fusion = {(a, b, (a+b) % 2): 1 for a,b in product(range(2), repeat=2)}
        fusion.update({(a,"x","x"): 1 for a in range(2)})
        fusion.update({("x",a,"x"): 1 for a in range(2)})
        fusion.update({("x","x",a): 1 for a in range(2)})
        fusion["x","x","x"] = 3
        dense = {key: fusion.get(key, 0) for key in product(labels, repeat=3)}
        selected = dict(inputs=("x",)*4, outputs=("x",))
        coords = list(P.pentagon_coordinates(labels, fusion, **selected))
        self.assertEqual(coords, list(P.pentagon_coordinates(labels, dense, **selected)))
        self.assertGreater(len(coords), 81)
        for coord in coords:
            terms = list(P.pentagon_terms(labels, fusion, coord))
            self.assertEqual(terms, list(P.pentagon_terms(labels, dense, coord)))
            for sign, keys in terms:
                self.assertEqual(len(keys), 2 if sign == 1 else 3)
                for a,b,c,d,e,f,al,be,ga,de in keys:
                    for i, edge in zip((al,be,ga,de), ((a,b,e),(e,c,d),(b,c,f),(a,f,d))):
                        self.assertTrue(1 <= i <= fusion.get(edge, 0))

    def test_invalid_domain_is_not_empty_success(self):
        for labels, fusion, selection in (
                ([], {}, {}), ([0,0], {(0,0,0):1}, {}),
                ([0], {(0,0,0):True}, {}), ([0], {(0,0,0):-1}, {}),
                ([0], {(0,0,1):1}, {}), ([0], {(0,0):1}, {}),
                ([0], {}, {"inputs":(0,0,0)}),
                ([0], {}, {"inputs":(0,0,0,1)}),
                ([0], {}, {"outputs":(0,0)}), ([0], {}, {"outputs":(1,)})):
            with self.subTest(labels=labels, fusion=fusion, selection=selection):
                with self.assertRaises(ValueError):
                    list(P.pentagon_coordinates(labels, fusion, **selection))

    def test_missing_f_is_an_explicit_caller_obligation(self):
        fusion = {(0,0,0): 1}
        coordinate, = P.pentagon_coordinates([0], fusion)
        terms = list(P.pentagon_terms([0], fusion, coordinate))
        self.assertEqual(terms, [(1, ((0,)*6+(1,)*4,)*2),
                                 (-1, ((0,)*6+(1,)*4,)*3)])
        with self.assertRaises(KeyError):
            for _, keys in terms:
                for key in keys:
                    {}[key]


if __name__ == "__main__":
    unittest.main()
